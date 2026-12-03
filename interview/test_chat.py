"""네트워크 호출 없이 대화 흐름을 확인한다."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import Mock, patch

from openai import APIConnectionError
import httpx

from chat import run_interview


def response(text):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])


class InterviewTests(unittest.TestCase):
    def test_previous_answer_is_available_in_next_turn(self):
        client = Mock()
        requests = []

        def complete(**kwargs):
            requests.append(kwargs["messages"][:])
            return response("그 프로젝트에서 맡은 역할은 무엇인가요?")

        client.chat.completions.create.side_effect = complete
        with patch("builtins.input", side_effect=["", "저는 민수입니다.", "검색 API를 개발했습니다.", "종료"]), redirect_stdout(StringIO()) as output:
            run_interview(client, "백엔드 개발자")

        self.assertEqual(len(requests), 2)
        self.assertIn({"role": "user", "content": "저는 민수입니다."}, requests[1])
        self.assertEqual(requests[1][-2]["role"], "assistant")
        self.assertEqual(requests[1][-1]["content"], "검색 API를 개발했습니다.")
        self.assertIn("면접을 종료합니다", output.getvalue())

    def test_failed_answer_is_not_kept_in_history(self):
        client = Mock()
        requests = []

        def complete(**kwargs):
            requests.append(kwargs["messages"][:])
            if len(requests) == 1:
                raise APIConnectionError(request=httpx.Request("POST", "https://api.upstage.ai/v1/chat/completions"))
            return response("성공한 답변에 대한 다음 질문입니다.")

        client.chat.completions.create.side_effect = complete
        with patch("builtins.input", side_effect=["실패할 답변", "다시 작성한 답변", "exit"]), redirect_stdout(StringIO()) as output:
            run_interview(client, "개발자")

        self.assertNotIn({"role": "user", "content": "실패할 답변"}, requests[1])
        self.assertIn("연결", output.getvalue())

    def test_eof_exits_without_calling_api(self):
        client = Mock()
        with patch("builtins.input", side_effect=EOFError), redirect_stdout(StringIO()) as output:
            run_interview(client, "개발자")
        client.chat.completions.create.assert_not_called()
        self.assertIn("면접을 종료합니다", output.getvalue())


if __name__ == "__main__":
    unittest.main()
