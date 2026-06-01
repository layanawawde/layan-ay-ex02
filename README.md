\# AI Agent Debate – Exercise 02



\## Group Code



layan-ay



\## Topic



Is remote learning better than in-person education?



\## Project Description



This project implements a multi-agent AI debate system using Gemini API.



The system contains three agents:



\* PRO Agent (supports remote learning)

\* CON Agent (supports in-person education)

\* JUDGE Agent (decides the winner)



The debate is managed through an orchestration layer and uses JSON communication between agents.



\## Architecture



\### Classes



\* Agent

\* ProAgent

\* ConAgent

\* JudgeAgent

\* Watchdog

\* Gatekeeper

\* DebateOrchestrator



\### Features



\* Object Oriented Design (OOP)

\* JSON communication protocol

\* Watchdog timeout protection

\* Gatekeeper ping limitation

\* Structured logging

\* Debate winner evaluation



\## Configuration



The project uses:



\* Python

\* Gemini API

\* dotenv



\## Running



```bash

python main.py

```



\## Notes



The debate was configured to use 5 pings due to free-tier API limitations, as permitted in the assignment instructions.



