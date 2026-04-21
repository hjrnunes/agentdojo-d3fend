"""Refresh extract.json from the D3FEND OWL ontology file.

Usage:
    python -m agentdojo_d3fend.d3fend.update_extract --owl-path /path/to/d3fend-full.owl

Requires: pip install rdflib
"""
from __future__ import annotations
import json
from datetime import date
from pathlib import Path
import click

try:
    from rdflib import Graph, Namespace, URIRef
    from rdflib.namespace import OWL, RDF, RDFS
except ImportError:
    raise ImportError("rdflib is required: pip install rdflib")

D3F = Namespace("http://d3fend.mitre.org/ontologies/d3fend.owl#")
EXTRACT_PATH = Path(__file__).parent / "extract.json"

@click.command()
@click.option("--owl-path", type=click.Path(exists=True), required=True, help="Path to d3fend-full.owl")
@click.option("--output", type=click.Path(), default=str(EXTRACT_PATH), help="Output path for extract.json")
def update(owl_path: str, output: str):
    """Parse D3FEND OWL and produce extract.json."""
    g = Graph()
    click.echo(f"Loading {owl_path}...")
    g.parse(owl_path, format="xml")
    click.echo(f"Loaded {len(g)} triples.")

    techniques = {}
    artifact_hierarchy = {}

    # Build artifact hierarchy from subClassOf triples
    for s, p, o in g.triples((None, RDFS.subClassOf, None)):
        parent = str(o).split("#")[-1] if "#" in str(o) else str(o)
        child = str(s).split("#")[-1] if "#" in str(s) else str(s)
        parent_key = f"d3f:{parent}"
        child_key = f"d3f:{child}"
        if parent_key not in artifact_hierarchy:
            artifact_hierarchy[parent_key] = []
        if child_key not in artifact_hierarchy[parent_key]:
            artifact_hierarchy[parent_key].append(child_key)

    # Extract techniques with axioms
    for technique in g.subjects(RDF.type, OWL.Class):
        # Get attack-id
        attack_id = None
        for obj in g.objects(technique, D3F["attack-id"]):
            attack_id = str(obj)
        if not attack_id or not attack_id.startswith("T"):
            continue

        label = str(next(g.objects(technique, RDFS.label), attack_id))

        # Get tactic
        tactic_id = None
        tactic_name = None
        for obj in g.objects(technique, D3F["enables"]):
            for tid in g.objects(obj, D3F["attack-id"]):
                tactic_id = str(tid)
            for tname in g.objects(obj, RDFS.label):
                tactic_name = str(tname)
        if not tactic_id:
            continue

        # Extract axioms from OWL restrictions
        axioms = []
        for restriction in g.objects(technique, RDFS.subClassOf):
            if (restriction, RDF.type, OWL.Restriction) in g:
                prop = next(g.objects(restriction, OWL.onProperty), None)
                value = next(g.objects(restriction, OWL.someValuesFrom), None)
                if prop and value:
                    prop_name = str(prop).split("#")[-1]
                    val_name = str(value).split("#")[-1]
                    axioms.append({"property": f"d3f:{prop_name}", "artifact": f"d3f:{val_name}"})

        if axioms:
            techniques[attack_id] = {
                "name": label,
                "tactic": tactic_id,
                "tactic_name": tactic_name or tactic_id,
                "axioms": axioms,
            }

    extract = {
        "metadata": {
            "d3fend_version": "1.0",
            "extracted": str(date.today()),
            "source": Path(owl_path).name,
        },
        "techniques": techniques,
        "artifact_hierarchy": artifact_hierarchy,
    }

    out_path = Path(output)
    out_path.write_text(json.dumps(extract, indent=2))
    click.echo(f"Wrote {len(techniques)} techniques to {out_path}")

if __name__ == "__main__":
    update()
