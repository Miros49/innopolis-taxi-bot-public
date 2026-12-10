import unittest
from unittest.mock import patch

from config import Settings
from services.telegram import create_bot


class TelegramConnectionTests(unittest.TestCase):
    def settings(self, proxy=None):
        return Settings(
            _env_file=None,
            TOKEN="123456789:example-test-token",
            ADMIN_ID="1",
            DATABASE_DSN="postgresql+asyncpg://user:password@localhost/db",
            TELEGRAM_PROXY_URL=proxy,
        )

    def test_empty_proxy_uses_default_session(self):
        for proxy in (None, "", "  "):
            with self.subTest(proxy=proxy):
                settings = self.settings(proxy)
                with patch("services.telegram.Bot") as bot_type:
                    with patch("services.telegram.AiohttpSession") as session_type:
                        create_bot(settings)
                session_type.assert_not_called()
                self.assertIsNone(bot_type.call_args.kwargs["session"])

    def test_proxy_is_passed_to_telegram_session(self):
        proxy = "socks5://user:example-password@proxy.example:1080"
        settings = self.settings(f" {proxy} ")
        with patch("services.telegram.Bot") as bot_type:
            with patch("services.telegram.AiohttpSession") as session_type:
                bot = create_bot(settings)
        session_type.assert_called_once_with(proxy=proxy)
        self.assertIs(bot, bot_type.return_value)
        self.assertIs(bot_type.call_args.kwargs["session"], session_type.return_value)
        self.assertEqual(bot_type.call_args.kwargs["default"].parse_mode, "HTML")

    def test_proxy_credentials_are_masked_in_settings(self):
        settings = self.settings("http://user:example-password@proxy.example:3128")
        self.assertNotIn("example-password", repr(settings))
        self.assertNotIn("example-password", settings.model_dump_json())


if __name__ == "__main__":
    unittest.main()
