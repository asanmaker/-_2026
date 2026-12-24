import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import bot


def update(user, text, chat=100, kind="private"):
    return {"message": {"chat": {"id": chat, "type": kind},
                        "from": {"id": user}, "text": text}}


class FixedGearTest(unittest.TestCase):
    def setUp(self):
        self.chats = {}

    def send(self, user, text, chat=100, kind="private"):
        with patch.object(bot, "api_request") as api:
            bot.handle_update("", self.chats, update(user, text, chat, kind))
            token, method, data = api.call_args.args
            self.assertEqual(method, "sendMessage")
            self.assertEqual(data["chat_id"], chat)
            self.assertTrue(data["reply_markup"]["resize_keyboard"])
            self.assertIsInstance(data["reply_markup"]["keyboard"], list)
            return data["text"]

    def test_build(self):
        self.send(1, "/start@AnyBot")
        self.assertEqual(bot.state(self.chats, (100, 1)), bot.MENU_STATE)
        self.send(1, "Собрать фикс")
        self.assertEqual(self.chats[(100, 1)], bot.BUILD_STATE)
        self.assertIn("Проверь пять", self.send(1, "Город"))
        self.assertEqual(self.chats[(100, 1)], bot.BUILD_STATE)
        out = self.send(1, "Город; Горизонтальные; 120; BSA 68; Перед + зад")
        self.assertIn("OLD 120", out)
        self.assertNotIn((100, 1), self.chats)

    def test_calculations(self):
        self.send(1, "Передача")
        self.assertEqual(self.chats[(100, 1)], bot.TOOLS_STATE)
        self.assertIn("10–35", self.send(1, "46/0"))
        self.assertEqual(self.chats[(100, 1)], bot.TOOLS_STATE)
        self.assertIn("2.71", self.send(1, "46/17"))
        self.assertNotIn((100, 1), self.chats)
        self.send(1, "Совместимость")
        out = self.send(1, "120 130 42 45 3/32 1/8 1/8")
        self.assertIn("не совпало", out)
        self.assertIn("3 мм", out)
        self.assertIn("слишком узкая", out)
        self.assertNotIn((100, 1), self.chats)

    def test_isolation_and_reset(self):
        self.send(1, "Собрать фикс")
        self.send(2, "Передача")
        self.send(1, "Передача", chat=200)
        self.assertIn("Чек-лист", self.send(1, "Чек-лист"))
        self.assertIn("2.71", self.send(1, "/ratio 46/17"))
        self.assertEqual(self.chats[(100, 1)], bot.BUILD_STATE)
        self.send(1, "/cancel")
        self.assertNotIn((100, 1), self.chats)
        self.assertEqual(self.chats[(100, 2)], bot.TOOLS_STATE)
        self.assertEqual(self.chats[(200, 1)], bot.TOOLS_STATE)
        self.send(2, "Отмена")
        self.assertNotIn((100, 2), self.chats)

    def test_failed_delivery_does_not_change_state(self):
        self.send(1, "Собрать фикс")
        with patch.object(bot, "api_request", side_effect=ValueError("API error")):
            with self.assertRaises(ValueError):
                bot.handle_update("", self.chats, update(1, "Передача"))
        self.assertEqual(self.chats[(100, 1)], bot.BUILD_STATE)

    def test_ignores_nontext_and_groups(self):
        with patch.object(bot, "api_request") as api:
            for event in (update(1, 42), update(1, "/start", kind="group"), {}):
                bot.handle_update("", self.chats, event)
            api.assert_not_called()

    def test_telegram_transport_json(self):
        response = io.BytesIO(json.dumps({"ok": True, "result": {"message_id": 1}}).encode())
        with patch.object(bot, "urlopen", return_value=response) as urlopen:
            data = {"chat_id": 100, "text": "Привет"}
            self.assertEqual(bot.api_request("0:demo", "sendMessage", data), {"message_id": 1})
            request = urlopen.call_args.args[0]
            self.assertEqual(request.method, "POST")
            self.assertEqual(json.loads(request.data), data)

    def test_demo_entrypoint(self):
        out = io.StringIO()
        with patch.object(bot.sys, "argv", ["bot.py", "--demo"]), \
             patch.object(bot, "api_request") as api, redirect_stdout(out):
            self.assertEqual(bot.main(), 0)
            api.assert_not_called()
        for example in ("MENU -> BUILD", "BUILD -> BUILD", "BUILD -> MENU",
                        "MENU -> TOOLS", "TOOLS -> TOOLS", "TOOLS -> MENU"):
            self.assertIn(example, out.getvalue())


if __name__ == "__main__":
    unittest.main()