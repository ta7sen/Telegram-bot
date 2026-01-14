from openai import OpenAI

class AIService:
    def __init__(self):
        # User provided OpenAI API Key
        self.api_key = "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"
        self.client = OpenAI(api_key=self.api_key)

    def generate_daily_summary(self, tasks):
        if not tasks:
            return "You have no pending tasks for today! Enjoy your day or add some new goals."

        task_list = "\n".join([f"- {t[1]}" for t in tasks])
        prompt = f"""
        The following is a list of tasks for a user today:
        {task_list}

        Please provide a concise, motivating daily briefing. 
        Summarize the tasks, suggest a logical order or priority if possible, and give a short encouraging closing statement.
        Keep it friendly and professional.
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini", # Using a standard model name
                messages=[
                    {"role": "system", "content": "You are a helpful productivity assistant."},
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating AI summary: {str(e)}\n\nHere are your tasks:\n{task_list}"
