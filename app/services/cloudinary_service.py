import cloudinary.uploader

def delete_from_cloudinary(public_ids: list[str]):
    for public_id in public_ids:
        try:
            result = cloudinary.uploader.destroy(public_id, invalidate=True)
            if result.get("result") not in ("ok", "not found"):
                print(f"Could not delete image: {public_id}")
        except Exception:
            print(f"Could not delete image: {public_id}")