"""BH-004 build checks; no real transactions or network calls."""
import unittest
from datetime import date
from unittest.mock import patch
import build


class GiftCardTests(unittest.TestCase):
    def render(self, url):
        original_load = build.load

        def load(name):
            value = original_load(name)
            if name == "site.json":
                value = dict(value, giftCardsUrl=url)
            return value

        with patch.object(build, "load", side_effect=load):
            return build.build()

    def test_disabled(self):
        pages = self.render(None)
        self.assertNotIn("gift-cards/index.html", pages)
        self.assertNotIn('id="gift-cards"', pages["index.html"])
        self.assertNotIn('href="gift-cards/"', pages["index.html"])
        self.assertNotIn("gift-cards/", pages.get("sitemap.xml", ""))

    def test_enabled(self):
        # Synthetic URL only; never use it as merchant configuration.
        url = "https://squareup.com/gift/TEST_ONLY/order"
        pages = self.render(url)
        home = pages["index.html"]
        gift = pages["gift-cards/index.html"]
        for html, location in [(home, "homepage"), (gift, "gift_cards_page")]:
            self.assertIn('href="' + url + '"', html)
            self.assertIn("gift_card_purchase_click", html)
            self.assertIn("link_location:'" + location + "'", html)
        self.assertIn('href="gift-cards/"', home)
        self.assertIn('href="../gift-cards/" aria-current="page"', gift)
        self.assertIn('href="../../gift-cards/"', pages["cheap-date-night/past/index.html"])
        if "sitemap.xml" in pages:
            self.assertIn("https://theblueheron.restaurant/gift-cards/", pages["sitemap.xml"])
            self.assertIn('rel="canonical" href="https://theblueheron.restaurant/gift-cards/"', gift)

    def test_campaign_dates(self):
        campaigns = build.load("gift-card-campaigns.json")
        for day in [date(2026, 11, 15), date(2026, 12, 7), date(2026, 12, 25)]:
            self.assertEqual("christmas-2026", build.active_gift_campaign(campaigns, day)["id"])
        for day in [date(2026, 11, 14), date(2026, 12, 26), date(2027, 2, 14)]:
            self.assertIsNone(build.active_gift_campaign(campaigns, day))
        self.assertEqual("", build.gift_campaign_block(None))

    def test_campaign_render(self):
        url = "https://squareup.com/gift/TEST_ONLY/order"
        active = build.active_gift_campaign(build.load("gift-card-campaigns.json"), date(2026, 12, 7))
        with patch.object(build, "active_gift_campaign", return_value=active):
            gift = self.render(url)["gift-cards/index.html"]
            self.assertIn("Good taste is a wonderful gift.", gift)
            self.assertIn('"@type": "WebPage"', gift)
        with patch.object(build, "active_gift_campaign", return_value=None):
            gift = self.render(url)["gift-cards/index.html"]
            self.assertNotIn("Good taste is a wonderful gift.", gift)
            self.assertIn("Good food makes a great gift.", gift)

    def test_bad_url(self):
        for url in ["http://squareup.com/gift/TEST/order",
                    "https://squareup.com.example.com/gift/TEST/order",
                    "https://app.squareup.com/dashboard",
                    "https://squareup.com/gift/TEST/order\n"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                build.gift_card_url({"giftCardsUrl": url})


if __name__ == "__main__":
    unittest.main()
