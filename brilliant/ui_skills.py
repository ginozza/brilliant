"""Pinned UI guides by Emil Kowalski (MIT). No remote code is executed."""

import re

REV = "3ee2f065beba5b627beba0217d79d17b9c2a8423"
PINS = {
    "animate-expo": "a42bda06edcf159dae061e2945a8f35c356921b943c01f37a22763f3627db71d",
    "animation-vocabulary": "776f03e7904100b39786b91b149ed994841ed0b502781abaa343ef90bae2a094",
    "apple-design": "a8ce2c78acb1a6cf79468750ed8a6649092743adae0cdff0e06e2ae1c91b135a",
    "ask-emil": "d586a56b8026b02f9b61348ce99277da148d83125d357453ca3e91091f1c2077",
    "ask-sonner": "e08327923c46f3117ed4842f74c8bcfbd4b18206808e14000b44b22a5c0fe1bc",
    "break-ui": "457d8e2ed646dfc6424837f000138b7b3737a506a35ce1c1bac362ba0c978e26",
    "choreograph": "24bb96af5992e79ffe84351403f25b43d3cad4dd7e8a8685dc415c376411f63a",
    "emil-design-eng": "4db1ce500c2cc1b1547027ef78aa9d6f12213ca9fb61a27053a10c5c3ac30e83",
    "fix-layout-shift": "ab1fd1a2cc41bee8719b38b01e39875affb431a44641584ab08088433838d21f",
    "gestures": "3430e22a121afed17612c0ea38b78b63ed5e15d38fb60aa66a956347715ebd04",
    "improve-animations": "beda0c7430f212891326e9a9381a704e00a5c8bc1dae7e4c2f1565a9c8831bbc",
    "learn-taste": "6d200986b1c77addaf30e85e4f87228ed6b109161554774adc7294698b6fd748",
    "mobile-native": "9a280928013d5a8fd16127bfc6ef37d27990ea26b13b8c391516d3207551862c",
    "pick-ui-library": "fa4833587f22fc686ea4731401c74b64ee27ea649bc0ab749a9921c819f37c7a",
    "prototype": "c645cead625ddd51ade4069b5c3c2db7a68777c794a605f8c5775dd401bd13f5",
    "ui-research": "3e169948bbb60659dffb8fe70aeb6cf39f256fddbb4caa8d142446048ba1a902",
    "write-swift": "acc3080cb91d8a9fe67dabca0da8c6c3f5dade16f0fedd41c532afcc9ada0f66",
}

MANUAL = {"ask-emil", "learn-taste", "prototype", "pick-ui-library"}
DESCRIPTIONS = {
    "animate-expo": "React Native and Expo motion",
    "animation-vocabulary": "Names for motion and interaction patterns",
    "apple-design": "Apple platform interface design",
    "ask-emil": "Choose a design workflow",
    "ask-sonner": "Sonner toast notifications",
    "break-ui": "Stress test UI with extreme content",
    "choreograph": "Coordinate multi-element UI transitions",
    "emil-design-eng": "Polish web interactions and UI details",
    "fix-layout-shift": "Diagnose and fix layout instability",
    "gestures": "Swipe, drag and touch interactions",
    "improve-animations": "Audit and improve UI animations",
    "learn-taste": "Capture design preferences",
    "mobile-native": "Native feel for mobile websites",
    "pick-ui-library": "Select a frontend library",
    "prototype": "Compare alternative UI prototypes",
    "ui-research": "Research interaction patterns",
    "write-swift": "Write idiomatic Swift",
}
REGISTRY = {
    name: dict(
        description=DESCRIPTIONS[name],
        source=f"github:emilkowalski/skills@{REV}/skills/{name}",
        sha256=checksum,
        license="MIT (Emil Kowalski)",
    )
    for name, checksum in PINS.items()
}

# First matching specialty wins. Keep video work on the creator-studio route.
CUES = {
    "ask-sonner": r"\bsonner\b",
    "write-swift": r"\bswift(?:ui)?\b",
    "fix-layout-shift": r"layout shifts?|\bcls\b|saltos? (?:de|del) (?:layout|dise[nñ]o)",
    "animate-expo": r"\bexpo\b|react native|reanimated",
    "apple-design": r"apple design|diseño de apple|human interface guidelines",
    "gestures": r"\bswipe\b|drag.to.dismiss|gestos t[aá]ctiles|touch gestures",
    "mobile-native": r"mobile web|web m[oó]vil|native feel",
    "break-ui": r"stress.test (?:the )?ui|rompe (?:la )?interfaz",
    "animation-vocabulary": r"animation glossary|vocabulario de animaci[oó]n",
    "ui-research": r"research ui|investiga patrones de interfaz",
    "choreograph": r"stagger|choreograph|coreograf",
    "improve-animations": r"improve (?:ui )?animations|mejorar? (?:las )?animaciones",
    "emil-design-eng": r"microinterac|polish (?:the )?ui|pulir (?:la )?interfaz",
}


def recommend(query, installed):
    query = query.casefold()
    for name in PINS:
        if re.search(r"(?:^|\s)[/$]" + re.escape(name) + r"\b", query):
            return name if installed.get(name, {}).get("sha256") == PINS[name] else None
    if re.search(
        r"\b(?:ffmpeg|remotion|video|vídeo|footage|fps|subtitles|subtítulos)\b", query
    ):
        return None
    for name, pattern in CUES.items():
        if (
            re.search(pattern, query)
            and installed.get(name, {}).get("sha256") == PINS[name]
        ):
            return name
    return None
