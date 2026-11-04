import json
import os
from pathlib import Path
import psycopg2
import yaml
from services.orchestrator.s101_corpus import verify_s101_corpus
from shared.schemas.agent import DataBinding

layer_id = 'S101_cell_101KR005G3A44_Obstruction'
layer = yaml.safe_load(Path('data/spatial_layer_registry.yaml').read_text())['layers'][layer_id]
binding = DataBinding(dataset_id=layer_id, relation=layer['physical_table'], geometry_column='geometry', srid=4326)
with psycopg2.connect(os.environ['S101_DB_URL']) as connection:
    connection.set_session(readonly=True, isolation_level='REPEATABLE READ')
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL statement_timeout='30000'")
        receipt = verify_s101_corpus(cursor, binding, layer['corpus_contract'])
Path('outputs/new20_development_test_20261104_v1/source_verifier_before.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2))
print(json.dumps({key:receipt.get(key) for key in ('status','row_count','source_dataset_ids','source_sha256','reason')}))
assert receipt['status']=='VERIFIED'

