from app.shared.llm.prompts.hellow_prompt import HellowPrompt


class HellowService:

    def __init__(self, llm_service):
        self.llm = llm_service

    async def get_hellow(self):
        return {"message": "hellow world arnoldo"}

    async def get_hellow_ai(self):
        prompt = HellowPrompt()
        result = await self.llm.run(prompt)

        return {"message": result.message, "model": result.model}
