import unittest
from io import BytesIO
from unittest.mock import patch

from backend.core.storage.workspace import Workspace
from backend.intelligence.feed_reader import FeedReader
from backend.intelligence.market_watch import MarketWatch
from backend.intelligence.sector_catalog import SectorCatalog
from backend.intelligence.translator import Translator


class MarketWatchFeedTests(unittest.TestCase):
    def test_selected_markets_use_only_available_rss_feeds(self):
        class FakeWorkspace:
            @staticmethod
            def read_config(_name, default=None):
                return {
                    "sectors": ["epicerie", "liquides", "frais", "dph", "bazar"],
                    "sources": [],
                    "show_all": False,
                }

        with patch.object(Workspace, "current", return_value=FakeWorkspace()):
            sources = MarketWatch().active_sources()

        urls = {source["url"] for source in sources}
        self.assertIn("https://www.grocerygazette.co.uk/feed/", urls)
        self.assertIn("https://www.retaildetail.eu/feed/", urls)
        self.assertIn("https://www.esmmagazine.com/feed", urls)
        self.assertIn(
            "https://www.foodmanufacture.co.uk/Info/FoodManufacture-RSS",
            urls,
        )
        self.assertIn(
            "https://www.dairyreporter.com/Info/DairyReporter-RSS",
            urls,
        )
        self.assertIn(
            "https://www.beveragedaily.com/Info/BeverageDaily-RSS",
            urls,
        )
        self.assertIn("https://www.decanter.com/feed/", urls)
        self.assertNotIn(
            "https://www.lsa-conso.fr/arc/outboundfeeds/rss/",
            urls,
        )
        self.assertTrue(all(source.get("status") != "restreint" for source in sources))

    def test_previously_saved_restricted_feed_is_not_collected(self):
        class FakeWorkspace:
            @staticmethod
            def read_config(_name, default=None):
                return {
                    "sectors": [],
                    "sources": [{
                        "name": "LSA Conso",
                        "url": "https://www.lsa-conso.fr/arc/outboundfeeds/rss/",
                        "lang": "fr",
                        "status": "verifie",
                    }],
                    "show_all": False,
                }

        with patch.object(Workspace, "current", return_value=FakeWorkspace()):
            sources = MarketWatch().active_sources()

        self.assertEqual(sources, [])

    def test_catalog_counts_distinct_available_feeds(self):
        dph = next(
            sector for sector in SectorCatalog.catalog()
            if sector["key"] == "dph"
        )
        available_urls = {
            source["url"]
            for source in SectorCatalog.get("dph")["sources"]
            if source.get("status") != "restreint"
        }

        self.assertEqual(dph["source_count"], len(available_urls))
        self.assertTrue(any(
            source["status"] == "restreint"
            for source in dph["sources"]
        ))

    def test_non_french_feed_languages_are_supported_by_translator(self):
        non_french = {
            source["lang"]
            for key in SectorCatalog.keys()
            for source in SectorCatalog.get(key)["sources"]
            if source.get("status") != "restreint"
            and source["lang"] != "fr"
        }

        self.assertTrue(non_french)
        self.assertTrue(non_french.issubset(Translator.SUPPORTED))

    def test_reader_uses_declared_xml_encoding(self):
        xml = (
            '<?xml version="1.0" encoding="windows-1252"?>'
            "<rss><channel><item><title>Le café d’été</title>"
            "<link>https://example.test/article</link>"
            "<description>Une actualité de marché.</description>"
            "</item></channel></rss>"
        ).encode("cp1252")

        class FakeResponse(BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                self.close()

        with patch(
            "backend.intelligence.feed_reader.urllib.request.urlopen",
            return_value=FakeResponse(xml),
        ):
            articles = FeedReader().fetch("https://example.test/feed.xml")

        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["title"], "Le café d’été")
        self.assertEqual(articles[0]["summary"], "Une actualité de marché.")


if __name__ == "__main__":
    unittest.main()
