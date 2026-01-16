from langfuse import observe
from global_vars import langfuse_client
from uuid import uuid4




class Processor():
    def __init__(self):
        self.session_id = str(uuid4())
        self.user_id = "user_123"

    @observe()
    def process_a(self, a):
        langfuse_client.update_current_trace(
            session_id=self.session_id,
            user_id=self.user_id,
            tags=["process_a", "processing"]
        )

        result = a + " processed by A"
        return result

    @observe()
    def process_b(self, b):
        langfuse_client.update_current_trace(
            session_id=self.session_id,
            user_id=self.user_id,
            tags=["process_b", "processing"]
        )

        result = b + " processed by B"
        return result

    @observe()
    def process(self, a, b):
        langfuse_client.update_current_trace(
            session_id=self.session_id,
            user_id=self.user_id,
            tags=["process", "main"]
        )

        result_a = self.process_a(a)
        result_b = self.process_b(b)

        return result_a, result_b


if __name__ == "__main__":
    processor = Processor()
    a, b = processor.process(a="data_for_A", b="data_for_B")
    print(a)
    print(b)
