import httpx

THE_CAT_API_BASE_URL = "https://api.thecatapi.com/v1"
THE_CAT_API_BREEDS_SEARCH = f"{THE_CAT_API_BASE_URL}/breeds/search"


async def verify_breed(breed_name: str) -> tuple[bool, str | None]:
    """
    Verify if a cat breed exists using TheCatAPI.

    Args:
        breed_name: Name of the breed to verify

    Returns:
        Tuple of (breed_exists: bool, error_message: str | None)
        - (True, None) if breed exists
        - (False, None) if breed doesn't exist
        - (False, error_message) if API call failed
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                THE_CAT_API_BREEDS_SEARCH, params={"q": breed_name}
            )

            if response.status_code != 200:
                return False, "TheCatAPI service is currently unavailable"

            breeds = response.json()
            if not breeds:
                return False, None

            breed_lower = breed_name.lower()
            for breed in breeds:
                if breed.get("name", "").lower() == breed_lower:
                    return True, None

            return False, None

    except httpx.TimeoutException:
        return False, "TheCatAPI service timeout"
    except httpx.RequestError as e:
        return False, f"TheCatAPI service error: {str(e)}"
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"
