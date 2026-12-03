"""실행: uv run python interview/chat.py"""

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, OpenAI


MODEL = "solar-mini-4"
ENV_PATH = Path(__file__).resolve().parents[2] / "sesac-day02" / ".env"
SYSTEM_PROMPT = """당신은 한국어로 진행하는 친절하고 전문적인 모의 면접관입니다.
아래 지원 직무를 참고하여 실제 면접처럼 진행하세요.
- 한 번에 질문을 하나만 하고 지원자의 답변을 기다리세요.
- 이전 답변의 프로젝트, 경험, 기술을 기억하여 구체적인 꼬리 질문을 하세요.
- 필요하면 짧은 피드백을 준 뒤 직무 역량, 협업, 문제 해결 질문을 이어가세요.
- 답변 예시를 먼저 대신 작성하지 마세요.
- 지원자가 피드백이나 총평을 요청하면 지금까지의 답변에 근거하여 강점과 개선점,
  더 좋은 답변을 위한 구체적인 조언을 제공하세요. 알 수 없는 사실은 지어내지 마세요.
"""


def run_interview(client, job):
    greeting = f"{job} 모의 면접을 시작하겠습니다. 지원 동기를 포함해 간단히 자기소개해 주세요."
    # 매 요청마다 이 목록을 보내 이전 질문과 답변을 기억하게 한다.
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + f"\n지원 직무: {job}"},
        {"role": "assistant", "content": greeting},
    ]
    print("종료: 종료 / exit / quit · 총평: 피드백이라고 입력하세요.")
    print(f"\n면접관: {greeting}")

    while True:
        try:
            answer = input("\n지원자: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if answer.lower() in {"종료", "exit", "quit"}:
            break
        if not answer:
            continue

        user_message = {"role": "user", "content": answer}
        try:
            completion = client.chat.completions.create(
                model=MODEL,
                messages=messages + [user_message],
                temperature=0.5,
                max_tokens=700,
            )
            reply = completion.choices[0].message.content
            if not reply or not reply.strip():
                print("면접관의 답변이 비어 있습니다. 다시 입력해 주세요.")
                continue
        except APIConnectionError:
            print("API 연결에 실패했습니다. 네트워크를 확인한 뒤 답변을 다시 입력해 주세요.")
            continue
        except APIStatusError as error:
            if error.status_code in {401, 403}:
                print("API 키 또는 모델 접근 권한을 확인해 주세요.")
                return
            if error.status_code == 429:
                print("API 사용 한도 또는 크레딧을 확인하고 잠시 후 다시 입력해 주세요.")
            else:
                print(f"API 오류(HTTP {error.status_code}). 답변을 다시 입력해 주세요.")
            continue

        # 요청이 성공했을 때만 이력을 추가한다.
        messages.extend([user_message, {"role": "assistant", "content": reply}])
        print(f"\n면접관: {reply}")

    print("\n면접을 종료합니다.")


def main():
    load_dotenv(ENV_PATH)
    api_key = os.getenv("UPSTAGE_API_KEY", "").strip()
    if not api_key:
        print(f"API 키가 없습니다. {ENV_PATH}에 UPSTAGE_API_KEY를 설정해 주세요.")
        return 1
    try:
        job = input("지원 직무 (기본: 신입 개발자): ").strip() or "신입 개발자"
        with OpenAI(
            api_key=api_key,
            base_url="https://api.upstage.ai/v1",
            timeout=60.0,
            max_retries=0,
        ) as client:
            run_interview(client, job)
    except (EOFError, KeyboardInterrupt):
        print("\n면접을 종료합니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
