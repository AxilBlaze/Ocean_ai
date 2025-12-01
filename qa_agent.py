import json
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA
from langchain_core.documents import Document

class QAAgent:
    def __init__(self, retriever):
        self.llm = ChatOpenAI(model_name="gpt-4o", temperature=0)
        self.retriever = retriever

    def generate_test_plan(self, query: str) -> str:
        """
        Generates a structured test plan based on the user query and retrieved documents.
        """
        if not self.retriever:
            return "Error: Knowledge Base not initialized. Please upload documents first."

        system_prompt = """
        You are a QA Automation Architect. Your goal is to generate detailed test cases based STRICTLY on the provided context.
        
        RULES:
        1. Do NOT invent features. Only generate tests based on the provided documentation.
        2. If the information is missing, state that you cannot generate the test.
        3. Output the result in a structured Markdown format.
        4. For each test case, cite the source document filename if available in the context.
        
        Format:
        ## Test Case: [Title]
        - **Objective**: [What is being tested]
        - **Pre-conditions**: [Setup required]
        - **Steps**: [Numbered list of steps]
        - **Expected Result**: [What should happen]
        - **Source**: [Filename]
        """

        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=True,
            chain_type_kwargs={
                "prompt": PromptTemplate(
                    template=system_prompt + "\n\nContext:\n{context}\n\nQuestion: {question}\n\nAnswer:",
                    input_variables=["context", "question"],
                )
            }
        )

        result = qa_chain.invoke({"query": query})
        
        # DEBUG: Print retrieved documents
        print(f"\n--- DEBUG: Retrieved Documents for query '{query}' ---")
        for doc in result.get("source_documents", []):
            print(f"Source: {doc.metadata.get('source', 'Unknown')}")
            print(f"Content Preview: {doc.page_content[:200]}...")
            print("---")
        print("------------------------------------------------\n")
        
        # Format output to include sources explicitly if not already handled by LLM nicely
        response_text = result["result"]
        
        # We can append source docs for debugging or extra clarity if needed, 
        # but the prompt asks the LLM to cite them.
        
        return response_text

    def generate_selenium_script(self, test_case: str, html_content: str) -> str:
        """
        Generates a Python Selenium script for a specific test case using the provided HTML.
        """
        
        prompt_template = """
        You are an Expert QA Automation Engineer. Write a Python Selenium script to execute the following test case.
        
        Test Case:
        {test_case}
        
        Target HTML Page Source:
        {html_content}
        
        Requirements:
        1. Use `selenium` with `webdriver`.
        2. Use `By.ID`, `By.NAME`, `By.CSS_SELECTOR`, or `By.XPATH` based on the provided HTML.
        3. Include assertions to verify the Expected Result.
        4. The script should be complete and runnable (assuming standard setup).
        5. Handle potential timing issues with `WebDriverWait` if necessary.
        6. Do NOT invent selectors. Use ONLY what is visible in the provided HTML.
        
        Output ONLY the Python code block.
        """
        
        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["test_case", "html_content"]
        )
        
        chain = prompt | self.llm
        
        # Truncate HTML if it's too long (though our checkout.html is small)
        # In a real app, we might need to be smarter about this.
        truncated_html = html_content[:15000] 
        
        response = chain.invoke({"test_case": test_case, "html_content": truncated_html})
        
        return response.content
