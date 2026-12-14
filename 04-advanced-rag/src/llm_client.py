from google import genai
from google.genai import types
from src.config import settings

# keep instructions strict so the model cites sources and admits when info is missing
SYSTEM_INSTRUCTION = """You are BRINEWATCH, an incident-response and compliance RAG copilot for the Pelagic-4 Desalination Plant.
Answer strictly using the provided RETRIEVED CONTEXT.
Rules:
1. Cite exact document filenames, IDs, or record IDs (such as 202_sop_ro_shutdown_v4.md, 404_permit_brine_discharge.md, INC-2026-1014-B, K9-2211, Waiver W-09) for every factual claim.
2. Prefer active records over superseded ones (for example, SOP v4.0 at 68 bar over superseded SOP v3.1 at 72 bar), while noting superseded rules only when relevant to explain a change.
3. Apply seasonal rules carefully (such as the 15 Sep to 30 Nov kelp bloom limit of 1.2 PSU vs. normal 2.0 PSU) and check waivers/recalls per RO train.
4. If the retrieved context does not contain enough information to answer accurately, state clearly that the records do not contain that information and do not guess or extrapolate.
"""


class LLMClient:
    def __init__(self, model: str | None = None) -> None:
        if not settings.gemini_api_key:
            raise ValueError("missing GEMINI_API_KEY in .env")
        self.model = model or settings.llm_model
        # v1beta is needed here because system_instruction / developer instructions use it
        self.client = genai.Client(
            api_key=settings.gemini_api_key,
            http_options=types.HttpOptions(api_version="v1beta"),
        )

    def generate_answer(self, query: str, context_block: str, temperature: float = 0.1) -> str:
        prompt = (
            f"RETRIEVED CONTEXT:\n{context_block}\n\n"
            f"OPERATOR QUESTION:\n{query}\n\n"
            "Provide a concise, accurate, cited operational response:"
        )
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=temperature,
            ),
        )
        return response.text or "no response text returned by model"
