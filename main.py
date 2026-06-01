import os
import json
import time
import threading
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("Missing GEMINI_API_KEY in .env file")

client = genai.Client(api_key=API_KEY)

TOPIC = "Is remote learning better than in-person education?"
MIN_PINGS = 5
MODEL = "gemini-flash-lite-latest"
SLEEP_SECONDS = 70

class Agent:
    def __init__(self, name, role, position):
        self.name = name
        self.role = role
        self.position = position
        self.history = []

    def ask_llm(self, prompt):
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text.strip()

    def respond(self, message):
        prompt = f"""
You are {self.role}.
Your position: {self.position}
Topic: {TOPIC}

You must reply in JSON only:
{{
  "agent": "{self.name}",
  "argument": "your argument here",
  "responds_to": "short reference to the previous message"
}}

Previous message:
{message}

Rules:
- Respectful debate.
- Strong disagreement is allowed.
- Use real facts.
- 3 to 4 sentences only.
"""
        try:
            reply = self.ask_llm(prompt)
            self.history.append({"role": self.role, "message": reply})
            return reply
        except Exception as e:
            return json.dumps({
                "agent": self.name,
                "argument": f"API error: {str(e)}",
                "responds_to": "quota or API failure"
            }, ensure_ascii=False)


class ProAgent(Agent):
    def __init__(self):
        super().__init__(
            "PRO",
            "Professor who supports remote learning",
            "Remote learning is better than in-person education"
        )


class ConAgent(Agent):
    def __init__(self):
        super().__init__(
            "CON",
            "Professor who opposes remote learning",
            "In-person education is better than remote learning"
        )


class JudgeAgent(Agent):
    def __init__(self):
        super().__init__(
            "JUDGE",
            "Neutral and fair judge",
            "Neutral judge based on persuasion, evidence, and response quality"
        )

    def judge(self, debate_log):
        summary = "\n".join(
            f"{entry['sender']}: {entry['message']}"
            for entry in debate_log
        )

        prompt = f"""
You are the parent/judge agent.
You must decide a winner. A tie is not allowed.

Topic:
{TOPIC}

Debate log:
{summary}

Return JSON only:
{{
  "winner": "PRO or CON",
  "reason": "4-5 sentence explanation",
  "score_pro": number,
  "score_con": number
}}
"""
        try:
            return self.ask_llm(prompt)
        except Exception as e:
            return json.dumps({
                "winner": "ERROR",
                "reason": f"Judge API error: {str(e)}",
                "score_pro": 0,
                "score_con": 0
            }, ensure_ascii=False)


class Watchdog:
    def __init__(self, timeout=60):
        self.timeout = timeout
        self.timer = None

    def start(self, callback):
        self.timer = threading.Timer(self.timeout, callback)
        self.timer.start()

    def reset(self):
        if self.timer:
            self.timer.cancel()

    def stop(self):
        if self.timer:
            self.timer.cancel()


class Gatekeeper:
    def __init__(self, max_pings):
        self.max_pings = max_pings
        self.count = 0

    def allow(self):
        if self.count >= self.max_pings:
            return False
        self.count += 1
        return True


class DebateOrchestrator:
    def __init__(self):
        self.pro = ProAgent()
        self.con = ConAgent()
        self.judge = JudgeAgent()
        self.gatekeeper = Gatekeeper(MIN_PINGS)
        self.watchdog = Watchdog()
        self.debate_log = []

    def log(self, sender, message):
        entry = {
            "sender": sender,
            "message": message,
            "timestamp": time.strftime("%H:%M:%S")
        }
        self.debate_log.append(entry)
        print(f"\n[{entry['timestamp']}] {sender}:\n{message}\n")
        print("-" * 60)

    def save_log(self):
        os.makedirs("logs", exist_ok=True)
        filename = f"logs/debate_{time.strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.debate_log, f, ensure_ascii=False, indent=2)
        print(f"\nLog saved to: {filename}")

    def run(self):
        print(f"Topic: {TOPIC}")
        print(f"Model: {MODEL}")
        print(f"Pings: {MIN_PINGS}")
        print("=" * 60)

        pro_message = self.pro.respond(f"Start the debate on: {TOPIC}")
        self.log("PRO", pro_message)

        round_num = 0

        while self.gatekeeper.allow():
            round_num += 1
            print(f"\nRound {round_num}/{MIN_PINGS}")

            timed_out = [False]

            def timeout_handler():
                timed_out[0] = True
                print("Timeout! Skipping this turn...")

            self.watchdog.start(timeout_handler)
            con_message = self.con.respond(pro_message)
            self.watchdog.reset()

            if not timed_out[0]:
                self.log("CON", con_message)

            time.sleep(SLEEP_SECONDS)

            self.watchdog.start(timeout_handler)
            pro_message = self.pro.respond(con_message)
            self.watchdog.reset()

            if not timed_out[0]:
                self.log("PRO", pro_message)

            time.sleep(SLEEP_SECONDS)

        print("\nJudge is making a decision...")
        verdict = self.judge.judge(self.debate_log)
        self.log("JUDGE", verdict)

        self.save_log()
        self.watchdog.stop()


if __name__ == "__main__":
    debate = DebateOrchestrator()
    debate.run()