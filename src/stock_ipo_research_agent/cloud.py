import os
from datetime import datetime, timezone
from pathlib import Path


def upload_outputs():
    bucket_name = os.getenv("GCS_BUCKET")
    if not bucket_name:
        return
    from google.cloud import storage
    bucket = storage.Client().bucket(bucket_name)
    run = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    for path in [Path("output/report.md"), *Path("cache").glob("*.pdf")]:
        if path.exists():
            bucket.blob(f"{run}/{path.name}").upload_from_filename(str(path))
            print(f"Uploaded {path.name}")


def save_figures(company, facts):
    table = os.getenv("BQ_TABLE")
    if not table or facts is None or not facts.figures:
        return
    from google.cloud import bigquery
    run_at = datetime.now(timezone.utc).isoformat()
    rows = [
        {"company": company.legal_name, "nse_symbol": company.nse_symbol,
         "source_url": facts.source_url, "run_at": run_at,
         **figure.model_dump(mode="json")}
        for figure in facts.figures
    ]
    config = bigquery.LoadJobConfig(
        autodetect=True, write_disposition="WRITE_APPEND",
        schema_update_options=["ALLOW_FIELD_ADDITION"])
    try:
        bigquery.Client().load_table_from_json(rows, table, job_config=config).result()
        print(f"Saved {len(rows)} figures to BigQuery")
    except Exception as error:  # never lose the report because of this
        print(f"BigQuery save failed: {error}")