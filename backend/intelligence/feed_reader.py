"""
Veille informative par flux RSS.

GRATUIT, sans cle API, sans compte : un flux RSS est un fichier
XML public, lu par une simple requete HTTP.

Un flux fournit, pour chaque article :

    - un titre
    - un lien
    - une date de publication
    - un resume

Le module les filtre par mots-cles metier, puis les croise avec
les fournisseurs presents dans la memoire.

Aucune donnee n'est inventee : un flux qui ne repond pas est
trace, et un article reste tel que sa source le publie.
"""

import re
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any
from typing import Dict
from typing import List


class FeedReader:

    TIMEOUT = 12

    USER_AGENT = (
        "Mozilla/5.0 (compatible; NOVABrain/1.0; "
        "+https://nova-brain.local)"
    )

    ITEM = re.compile(
        r"<(item|entry)\b[^>]*>(.*?)</\1>",
        re.IGNORECASE | re.DOTALL,
    )

    TITLE = re.compile(
        r"<title[^>]*>(.*?)</title>",
        re.IGNORECASE | re.DOTALL,
    )

    LINK = re.compile(
        r"<link[^>]*>(.*?)</link>",
        re.IGNORECASE | re.DOTALL,
    )

    LINK_HREF = re.compile(
        r"<link[^>]*href=[\"']([^\"']+)[\"']",
        re.IGNORECASE,
    )

    DATE = re.compile(
        r"<(pubDate|published|updated|dc:date)[^>]*>"
        r"(.*?)</\1>",
        re.IGNORECASE | re.DOTALL,
    )

    #
    # Le resume : on capture le CONTENU de la balise, sans exiger
    # que le nom soit repete a l'identique dans la fermeture
    # (certains flux ecrivent </description > avec une espace).
    #

    SUMMARY = re.compile(
        r"<(description|summary|content:encoded)\b[^>]*>"
        r"(.*?)</(?:description|summary|content:encoded)\s*>",
        re.IGNORECASE | re.DOTALL,
    )

    def __init__(self):

        self.errors: List[str] = []

    #
    # --------------------------------------------------
    # Nettoyage

    def _text(self, raw: str) -> str:

        if not raw:
            return ""

        text = str(raw)

        #
        # 1. CDATA d'abord : sinon le retrait des balises casse
        #    le marqueur et ne laisse que des debris.
        #

        text = re.sub(
            r"<!\[CDATA\[(.*?)\]\]>",
            r"\1",
            text,
            flags=re.DOTALL,
        )

        #
        # 2. puis les balises HTML residuelles
        #

        text = re.sub(r"<[^>]+>", " ", text)

        #
        # 3. entites XML et HTML
        #

        text = (
            text.replace("&amp;", "&")
            .replace("&quot;", '"')
            .replace("&#39;", "'")
            .replace("&apos;", "'")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&nbsp;", " ")
            .replace("&laquo;", "\u00ab")
            .replace("&raquo;", "\u00bb")
            .replace("&eacute;", "\u00e9")
            .replace("&egrave;", "\u00e8")
            .replace("&agrave;", "\u00e0")
            .replace("&ccedil;", "\u00e7")
        )

        text = re.sub(
            r"&#x([0-9a-fA-F]+);",
            lambda m: chr(int(m.group(1), 16)),
            text,
        )

        text = re.sub(
            r"&#(\d+);",
            lambda m: chr(int(m.group(1))),
            text,
        )

        return re.sub(r"\s+", " ", text).strip()

    def _date(self, raw: str) -> str:

        text = self._text(raw)

        if not text:
            return ""

        for fmt in (
            "%a, %d %b %Y %H:%M:%S %z",
            "%a, %d %b %Y %H:%M:%S %Z",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%d",
        ):

            try:

                return datetime.strptime(
                    text[:31].strip(),
                    fmt,
                ).strftime("%Y-%m-%d")

            except ValueError:

                continue

        match = re.match(r"^(\d{4})-(\d{2})-(\d{2})", text)

        if match:

            return match.group(0)

        return ""

    #
    # --------------------------------------------------
    # Lecture d'un flux

    def fetch(self, url: str) -> List[Dict[str, Any]]:

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.USER_AGENT,
                "Accept": (
                    "application/rss+xml,"
                    "application/atom+xml,"
                    "application/xml,text/xml,*/*"
                ),
            },
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=self.TIMEOUT,
            ) as response:

                payload = response.read()

        except urllib.error.HTTPError as error:

            self.errors.append(
                f"{url} : HTTP {error.code}"
            )

            return []

        except Exception as error:

            self.errors.append(
                f"{url} : {type(error).__name__}"
            )

            return []

        declaration = re.match(
            rb"\s*<\?xml[^>]*encoding=[\"']([^\"']+)[\"']",
            payload[:256],
            re.IGNORECASE,
        )
        encodings = []
        if declaration:
            encodings.append(declaration.group(1).decode("ascii", "ignore"))
        encodings.extend(("utf-8-sig", "cp1252", "latin-1"))
        content = ""
        for encoding in dict.fromkeys(encodings):
            try:
                content = payload.decode(encoding)
                break
            except (UnicodeDecodeError, LookupError):
                continue

        if not content:

            self.errors.append(
                f"{url} : encodage illisible"
            )

            return []

        articles: List[
            Dict[str, Any]
        ] = []

        for match in self.ITEM.finditer(content):

            block = match.group(2)

            title = self.TITLE.search(block)

            link = self.LINK.search(block)

            href = self.LINK_HREF.search(block)

            date = self.DATE.search(block)

            summary = self.SUMMARY.search(block)

            title_text = self._text(
                title.group(1)
            ) if title else ""

            if not title_text:
                continue

            link_text = ""

            if link:

                link_text = self._text(
                    link.group(1)
                )

            if not link_text and href:

                link_text = href.group(1)

            articles.append(
                {
                    "title": title_text,
                    "link": link_text,
                    "date": (
                        self._date(date.group(2))
                        if date
                        else ""
                    ),
                    "summary": self._text(
                        summary.group(2)
                    )[:400] if summary else "",
                    "source": url,
                }
            )

        return articles
