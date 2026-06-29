import time
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

class JudgeAgent:
    """
    The Logic Auditor.
    Compares baseline vs friction metrics, and parses the hypothesis for rationality.
    """
    def __init__(self, model_name="openai/gpt-oss-120b"):
        self.llm = ChatGroq(model_name=model_name, temperature=0.1, max_retries=2)
        
        self.prompt = PromptTemplate(
            input_variables=["hypothesis", "baseline", "stress"],
            template="""You are the Logic Auditor (Judge) for a Quantitative Hedge Fund.
Review the following trading strategy hypothesis and its backtest performance.

Hypothesis:
{hypothesis}

Baseline Metrics (No Friction):
{baseline}

Stress Test Metrics (With Market Friction):
{stress}

RULES FOR APPROVAL (Strictly Enforced):
1. The Stress Test Sharpe Ratio MUST be >= 0.1.
2. The Sharpe Ratio MUST NOT drop by more than 50% from Baseline to Stress Test.
3. The core reasoning must be economically sound, based on corporate fundamentals or robust market mechanics (not statistical anomalies, random math, or arbitrary price thresholds).

Evaluate the strategy against these rules.
Answer strictly by starting with 'APPROVE' or 'REJECT', followed by a highly detailed 2-3 sentence explanation of your decision. If it fails due to metrics, explain specifically why the performance decay or negative yield makes it unviable. If it fails rationality, explain why the hypothesis is fundamentally flawed."""
        )
        self.chain = self.prompt | self.llm
        
    def audit_strategy(self, backtest_metrics: dict, stress_test_metrics: dict, hypothesis: str) -> dict:
        """
        Audits the logic and yields decay using the LLM to generate detailed reasoning.
        """
        for attempt in range(5):
            time.sleep(2.5)
            try:
                response = self.chain.invoke({
                    "hypothesis": hypothesis,
                    "baseline": str(backtest_metrics),
                    "stress": str(stress_test_metrics)
                })
                content = response.content.strip()
                
                decision = "REJECTED"
                reason = content
                
                if content.startswith("REJECT"):
                    decision = "REJECTED"
                    reason = content[6:].strip(" :\n-")
                elif content.startswith("APPROVE"):
                    decision = "APPROVED"
                    reason = content[7:].strip(" :\n-")
                    
                return {
                    "decision": decision,
                    "reason": reason
                }
            except Exception as e:
                error_str = str(e).lower()
                if any(x in error_str for x in ["429", "rate limit", "insufficient_quota", "402", "credit", "balance", "out of tokens"]):
                    print(f"API Token/Credit Limit Exhausted in Judge! Stopping execution.")
                    import sys
                    sys.exit(0)
                print(f"Judge Agent: API error ({e}), retrying in 2.5s...")
                time.sleep(2.5)
                continue
                
        return {
            "decision": "REJECTED",
            "reason": "Judge Agent API Error during rationality check."
        }
