"""Image processing functions for enhancement and upscaling."""

import io
import time
import logging
from PIL import Image as PILImage
from google import genai
from google.genai import types


def enhance_image(image_bytes: bytes, client: genai.Client, config) -> bytes:
    """Enhance the input image using the configured Imagen 3 model.

    Args:
        image_bytes: The raw bytes of the image to enhance.
        client: The initialized genai.Client.
        config: Configuration object containing enhancement settings.

    Returns:
        The enhanced image as bytes.
    """
    logging.info(f"Running Enhancement ({config.enhance.model_id})...")
    start_time = time.time()
    response = client.models.edit_image(
        model=config.enhance.model_id,
        prompt=config.enhance.prompt,
        reference_images=[
            types.RawReferenceImage(
                reference_id=1, reference_image=types.Image(image_bytes=image_bytes)
            )
        ],
        config=types.EditImageConfig(
            number_of_images=1,
            base_steps=config.enhance.steps,
            negative_prompt=config.enhance.negative_prompt,
            output_mime_type=config.pipeline.output_mime_type,
        ),
    )
    elapsed = time.time() - start_time
    logging.info(f"Enhancement completed in {elapsed:.2f}s")
    return response.generated_images[0].image.image_bytes


def upscale_image(image_bytes: bytes, client: genai.Client, config) -> bytes:
    """Upscale the input image using the configured Imagen 4 model.

    Args:
        image_bytes: The raw bytes of the image to upscale.
        client: The initialized genai.Client.
        config: Configuration object containing upscaling settings.

    Returns:
        The upscaled image as bytes.
    """
    logging.info(f"Running Upscale ({config.upscale.model_id})...")
    start_time = time.time()
    img = PILImage.open(io.BytesIO(image_bytes))

    current_pixels = img.width * img.height
    max_input_pixels = config.upscale.max_output_pixels // (
        config.upscale.factor_int * config.upscale.factor_int
    )

    if current_pixels > max_input_pixels:
        logging.info(
            f"Image is large ({img.width}x{img.height}). Downscaling first to let AI rebuild crisp details..."
        )
        scale_factor = (max_input_pixels / current_pixels) ** 0.5
        new_width = int(img.width * scale_factor)
        new_height = int(img.height * scale_factor)

        img = img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)

        img_byte_arr = io.BytesIO()
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(img_byte_arr, format="JPEG", quality=config.pipeline.jpeg_quality)
        image_bytes = img_byte_arr.getvalue()

    response = client.models.upscale_image(
        model=config.upscale.model_id,
        image=types.Image(image_bytes=image_bytes),
        upscale_factor=config.upscale.factor,
        config=types.UpscaleImageConfig(
            output_mime_type=config.pipeline.output_mime_type,
            enhance_input_image=config.upscale.enhance_input,
            image_preservation_factor=config.upscale.image_preservation_factor,
        ),
    )
    elapsed = time.time() - start_time
    logging.info(f"Upscale completed in {elapsed:.2f}s")
    return response.generated_images[0].image.image_bytes
