"""Main execution module for image enhancement and upscaling."""

import time
import logging
from google import genai
from google.cloud import storage
from src.utils.config import get_cfg
from datetime import datetime
from src.blob_processing import process_blob

run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# --- LOGGING CONFIG ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

config = get_cfg()


def batch_process_images():
    """Run the batch processing pipeline over images in the source bucket."""
    # Initialize the modern Gen AI Client
    client = genai.Client(
        vertexai=True, project=config.project_id, location=config.location
    )

    # Initialize Storage Client
    storage_client = storage.Client(project=config.project_id)
    bucket = storage_client.bucket(config.bucket_name)

    # List all files recursively
    blobs = bucket.list_blobs(prefix=config.source_prefix)

    logging.info(
        f"Scanning gs://{config.bucket_name}/{config.source_prefix} for images..."
    )

    for blob in blobs:
        if not blob.name.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".tiff")):
            continue

        # Logic to maintain the nested folder structure
        relative_path = blob.name[len(config.source_prefix) :].lstrip("/")
        destination_blob_name = f"{config.dest_prefix}{run_timestamp}/{relative_path}"
        if not config.pipeline.overwrite_existing and storage.Blob(
            bucket=bucket, name=destination_blob_name
        ).exists(storage_client):
            logging.info(f"Skipping {relative_path} (Already exists)")
            continue

        logging.info(f"Processing: {relative_path}...")
        total_start_time = time.time()

        try:
            process_blob(blob, client, bucket, destination_blob_name, config)
            total_elapsed = time.time() - total_start_time
            logging.info(
                f"Saved to: {destination_blob_name} (Total processing time: {total_elapsed:.2f}s)"
            )
        except Exception as e:
            logging.error(f"Failed to process {relative_path}: {e}")


if __name__ == "__main__":
    batch_process_images()
