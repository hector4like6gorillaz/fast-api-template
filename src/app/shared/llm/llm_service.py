import json, re


class LLMService:

    def __init__(self, gemini_service):
        self.gemini_service = gemini_service

    async def run(self, prompt):
        response = await self.gemini_service.client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt.prompt_text,
        )

        text = response.text.strip()

        # --- limpiar Markdown ---
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise ValueError("No JSON found in Gemini response")
        clean_text = match.group(0)

        # --- parse JSON ---
        data = json.loads(clean_text)

        # --- parse Pydantic ---
        if prompt.schema_class:
            return prompt.schema_class(**data)
        return data
