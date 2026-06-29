import json
import time
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

class CreatorAgent:
    def __init__(self, model_name="openai/gpt-oss-120b"):
        # We enforce JSON structure using the model's json generation if supported, or via prompt
        self.llm = ChatGroq(
            model_name=model_name, 
            temperature=0.7,
            max_retries=2
        )
        
        self.base_prompt = """You are a Principal Quantitative Developer for a top-tier Hedge Fund.
Given the following SEC 10-K filing excerpt for the target company:
{raw_filing_text}

And the following historical strategy failures to AVOID:
{past_failures}

Your task is to generate a robust, statistically sound trading hypothesis based on the SEC filings, and translate it into a Backtrader strategy in Python.

CRITICAL REQUIREMENTS FOR SUCCESS:
1. Risk Management: You MUST implement strict risk management. Include stop-loss and take-profit logic (e.g., exit if a trade drops by a certain percentage). Do not trade blindly.
2. Signal Quality: Combine indicators (e.g., RSI with SMA) but use LAX parameters so trades actually trigger (e.g., RSI < 45 for oversold, instead of < 30).
3. Position Sizing: Use `self.order_target_percent(target=0.95)` to automatically buy multiple shares using 95% of available cash in a single transaction.
4. Swing Trading Holding Periods: You MUST force a trade exit if the position has been held for 90 days to avoid the next earnings cycle gap. You should target an average hold of 2-6 weeks. Track holding duration using `len(self) - self.bar_executed`.
5. Execution Timing: Execute trades on the daily close to avoid intraday noise. In Backtrader, use `exectype=bt.Order.Close` (e.g., `self.sell(exectype=bt.Order.Close)` or `self.order_target_percent(target=0.0, exectype=bt.Order.Close)`).

CONSTRAINTS:
1. Output your response using exactly these XML tags:
<hypothesis>
Clear plain-text economic reasoning here based on the SEC filings and technical logic.
</hypothesis>
<code>
import backtrader as bt

class GeneratedStrategy(bt.Strategy):
    params = (
        ('stop_loss', 0.05),
        ('take_profit', 0.10),
        # Define other lax parameters here
    )
    
    def __init__(self):
        # Initialize custom robust indicators here
        self.bar_executed = 0
        
    def next(self):
        # Implement entry/exit logic WITH strict risk management
        if not self.position:
            # Buy logic using multiple shares
            # e.g., self.order_target_percent(target=0.95)
            # self.bar_executed = len(self)
            pass
        else:
            # Risk management, 90-day time limit, and sell logic
            # e.g., if len(self) - self.bar_executed >= 90: self.order_target_percent(target=0.0, exectype=bt.Order.Close)
            pass
</code>
2. The strategy class MUST be named 'GeneratedStrategy' and inherit from bt.Strategy.
3. Parameterize all constants in the `params` tuple.
4. Handle position gating inside `next()` (e.g., `if not self.position:`).
5. Ensure mathematical indicators map arrays using valid Backtrader syntax.
"""

        self.error_prompt = """
WARNING: Your previous code execution failed with the following traceback:
{error_traceback}

You MUST debug the syntax, fix the offending lines, and provide the corrected JSON.
"""

    def generate_strategy(self, raw_filing_text: str, past_failures: list, error_traceback: str = "") -> dict:
        """
        Generates structured JSON (hypothesis and code) based on filing text and past failures.
        Applies error correction if traceback is present.
        """
        prompt_text = self.base_prompt
        if error_traceback:
            prompt_text += self.error_prompt
            
        prompt = PromptTemplate(
            input_variables=["raw_filing_text", "past_failures", "error_traceback"],
            template=prompt_text
        )
        
        chain = prompt | self.llm
        
        # Format failures nicely
        failures_str = "\\n".join([f"- {f['metadata']['strategy_id']} Failed because: {f['document']}" for f in past_failures]) if past_failures else "None"
        
        for attempt in range(5):
            time.sleep(2.5)
            try:
                response = chain.invoke({
                    "raw_filing_text": raw_filing_text,
                    "past_failures": failures_str,
                    "error_traceback": error_traceback
                })
                
                content = response.content.strip()
                import re
                hyp_match = re.search(r'<hypothesis>(.*?)</hypothesis>', content, re.DOTALL)
                code_match = re.search(r'<code>(.*?)</code>', content, re.DOTALL)
                
                if hyp_match and code_match:
                    code_text = code_match.group(1).strip()
                    if code_text.startswith("```python"):
                        code_text = code_text[9:]
                    elif code_text.startswith("```"):
                        code_text = code_text[3:]
                    if code_text.endswith("```"):
                        code_text = code_text[:-3]
                    return {
                        "hypothesis": hyp_match.group(1).strip(),
                        "code": code_text.strip()
                    }
                else:
                    raise ValueError("Could not find XML tags in response")
            except Exception as e:
                error_str = str(e).lower()
                if any(x in error_str for x in ["429", "rate limit", "insufficient_quota", "402", "credit", "balance", "out of tokens"]):
                    print(f"API Token/Credit Limit Exhausted in Creator! Stopping execution.")
                    import sys
                    sys.exit(0)
                print(f"Creator error attempt {attempt}: {e}")
                time.sleep(2.5)
                continue
        return {"hypothesis": "Failed to generate", "code": ""}
