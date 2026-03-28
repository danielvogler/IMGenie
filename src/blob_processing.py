"""Blob processing functions for handling Google Cloud Storage objects."""

import time
import logging
from google import genai
from src.image_processing import enhance_image, upscale_image


def process_blob(
    blob, client: genai.Client, bucket, destination_blob_name: str, config
):
    """Pull image bytes, run configured pipelines, and upload the result.

    Args:
        blob: The GCS blob representing the source image.
        client: The initialized genai.Client.
        bucket: The destination GCS bucket.
        destination_blob_name: The target path in the GCS bucket.
        config: Configuration object.
    """
    logging.info(
        f"Downloading original image (Size: {(blob.size or 0) / (1024 * 1024):.2f} MB)..."
    )
    start_time = time.time()
    image_bytes = blob.download_as_bytes(timeout=config.pipeline.gcs_timeout)
    elapsed = time.time() - start_time
    logging.info(f"Download completed in {elapsed:.2f}s")

    # 1. Enhance
    if config.pipeline.run_enhance:
        image_bytes = enhance_image(image_bytes, client, config)

    # 2. Upscale
    if config.pipeline.run_upscale:
        image_bytes = upscale_image(image_bytes, client, config)

    logging.info(
        f"Uploading processed image to {destination_blob_name} (Size: {len(image_bytes) / (1024 * 1024):.2f} MB)..."
    )
    start_time = time.time()
    # 3. Upload to destination
    dest_blob = bucket.blob(destination_blob_name)
    dest_blob.upload_from_string(
        image_bytes,
        content_type=config.pipeline.output_mime_type,
        timeout=config.pipeline.gcs_timeout,
    )
    elapsed = time.time() - start_time
    logging.info(f"Upload completed in {elapsed:.2f}s")
