"""schema.org JSON-LD for the conference, for search engine rich results."""

import json

from config import Config

# Escape the characters that could end a <script> element or open a comment.
_SCRIPT_SAFE = str.maketrans({"<": "\\u003c", ">": "\\u003e", "&": "\\u0026"})


def event_json_ld(config: Config) -> str:
    """Return the Event as JSON, safe to place inside a <script> element."""
    event = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": "EuroPython 2027",
        "description": config.description,
        "url": f"{config.site_url}/",
        "image": f"{config.site_url}/{config.og_image}",
        "startDate": "2027-07-19",
        "endDate": "2027-07-25",
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/MixedEventAttendanceMode",
        "location": {
            "@type": "Place",
            "name": "ICE Kraków Congress Centre",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "ul. Marii Konopnickiej 17",
                "postalCode": "30-302",
                "addressLocality": "Kraków",
                "addressCountry": "PL",
            },
        },
        "organizer": {
            "@type": "Organization",
            "name": "EuroPython Society",
            "url": "https://www.europython-society.org/",
        },
    }
    return json.dumps(event, ensure_ascii=False, indent=2).translate(_SCRIPT_SAFE)
