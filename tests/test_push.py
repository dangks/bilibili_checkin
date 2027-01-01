import unittest
from unittest.mock import MagicMock, patch

import main
import push


class TestServerChanPush(unittest.TestCase):
    def test_send_to_server_chan_turbo_success(self):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"code": 0, "message": ""}
        with patch.object(push.requests, "post", return_value=mock_resp) as mock_post:
            ok = push.send_to_server_chan("SCT12345abc", "任务通知", "### 内容")
        self.assertTrue(ok)
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertEqual(args[0], "https://sctapi.ftqq.com/SCT12345abc.send")
        self.assertEqual(kwargs["data"], {"title": "任务通知", "desp": "### 内容"})

    def test_send_to_server_chan_sc3_uid_url(self):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"code": 0, "message": ""}
        with patch.object(push.requests, "post", return_value=mock_resp) as mock_post:
            ok = push.send_to_server_chan("sctp9876tXYZ", "标题", "正文")
        self.assertTrue(ok)
        self.assertEqual(
            mock_post.call_args.args[0],
            "https://9876.push.ft07.com/send/sctp9876tXYZ.send",
        )

    def test_send_to_server_chan_failure_returns_false(self):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"code": 40001, "message": "invalid key"}
        with patch.object(push.requests, "post", return_value=mock_resp):
            ok = push.send_to_server_chan("SCTbad", "标题", "正文")
        self.assertFalse(ok)

    def test_dispatch_notifications_supports_server_chan_and_pushplus(self):
        sample_results = [{"account_index": 1, "tasks": {"直播签到": (True, "ok")}, "user_info": None}]
        with patch.object(main, "send_to_pushplus") as mock_pp,              patch.object(main, "send_to_server_chan") as mock_sc:
            main.dispatch_notifications({"PUSH_PLUS_TOKEN": "", "SERVER_CHAN_KEY": "SCT999"}, sample_results)
            mock_pp.assert_not_called()
            mock_sc.assert_called_once()
            self.assertEqual(mock_sc.call_args.args[0], "SCT999")

        with patch.object(main, "send_to_pushplus") as mock_pp,              patch.object(main, "send_to_server_chan") as mock_sc:
            main.dispatch_notifications({"PUSH_PLUS_TOKEN": "pp1", "SERVER_CHAN_KEY": "SCT999"}, sample_results)
            mock_pp.assert_called_once()
            mock_sc.assert_called_once()


if __name__ == "__main__":
    unittest.main()
