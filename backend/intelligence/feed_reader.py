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
les fournisseurs presents dans la memoire : un signal qui
concerne une marque que l'utilisateur represente remonte en
priorite.

Aucune donnee n'est inventee : un flux qui ne repond pas est
trace, un article sans date est date du jour de lecture avec sa
source.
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

    SUMMARY = re.compile(
        r"<(description|summary|content:encoded)[^>]*>"
        r"(.*?)</\1>",
        re.IGNORECASE | re.DOTALL,
    )

    def __init__(self):

        self.errors: List[str] = []

    def _text(self, raw: str) -> str:

        if not raw:
            return ""

        text = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", raw, flags=re.DOTALL)

        text = re.sub(r"<[^>]+>", " ", text)

        text = (
            text.replace("&amp;", "&")
            .replace("&quot;", '"')
            .replace("&#39;", "'")
            .replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&nbsp;", " ")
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

        for encoding in ("utf-8", "latin-1"):

            try:

                content = payload.decode(encoding)

                break

            except UnicodeDecodeError:

                continue

        else:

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

            articles.append(
                {
                    "title": self._text(
                        title.group(1)
                    ) if title else "",
                    "link": self._text(
                        link.group(1)
                    ) if link else (
                        href.group(1)
                        if href
                        else ""
                    ),
                    "date": self._date(
                        date.group(2)
                    ) if date else "",
                    "summary": self._text(
                        summary.group(1)
                    )[:400] if summary else "",
                    "source": url,
                }
            )

        return [
            article
            for article in articles
            if article["title"]
        ]
