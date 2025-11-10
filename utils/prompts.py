def infer_1(query: str, hints_background: str) -> str:
    return f"""
    Please answer the following question:

    Question: {query}
    The following hints might assist you.
    1. background:{hints_background}
    Please provide an accurate and detailed response.
    """

def infer_2(query: str, hints_definition: str) -> str:
    return f"""
    Please answer the following question:
    Question: {query}
    The following hints might assist you.
    1. some key definition:{hints_definition}
    Please provide an accurate and detailed response.
    """

def infer_3(query: str, hints_methodology: str) -> str:
    return f"""
    Please answer the following question:
    Question: {query}
    The following hints might assist you.
    1. hints_methodology:{hints_methodology}
    Please provide an accurate and detailed response.
    """


def infer_4(query: str, hints_background: str, hints_definition: str, hints_methodology: str) -> str:
    return f"""
    Please answer the following question:
    Question: {query}
    The following hints might assist you.
    1. background:{hints_background}
    2. some key definition:{hints_definition}
    3. hints_methodology:{hints_methodology}
    Please provide an accurate and detailed response.
    """


def infer(query: str) -> str:
    return f"""
    Please answer the following question:
    Question: {query}
    Please provide an accurate and detailed response.
    """


def judge(query: str, checklist: str, response: str, golden_truth: str) -> str:
    return f"""
    
        **Task:** Judge the following answer to an academic question, based on the provided hints of the question, the checklist on how to judge the answer, and the reasoning path to the answer.

        # Judgement Criteria:
        1. You should judge in two main aspects:
            1.1) Aspect 1: You should judge if the **answer** corresponds to the golden answer:
                - 1 point: the answer contains all the information of the golden answer.
                - 0 point: The answer receives 0 points if it completely fails to meet or only partially meets the key information required by the golden answer, or if there are contradictions.
            1.2) Aspect 2: Given every item in the checklist, you should judge independently if the answer meet the requirement. The hints are provided to help you judge:
                - 1 point: if the reasoning and answer meets the requirement
                - 0 point: if the reasoning and answer do not meet the requirement, or only partially meet the requirement, it is also 0 point.

        # Data Information
        ## Below are the inputs:
        - Question: {query}
        - Checklist: {checklist}
        ## Below are the outputs:
        - Attempted Answer: {response}
        ## Below is the golden output:
        - Golden Answer: {golden_truth}

        # Output format: you should response strictly in the json format below. Note that the number of items in the checklist should be equal to the number of items in the justifications and scores for the aspect 2. The number of checklist items can vary.
        ```json
        {{
        "aspect_1_analysis": "Give the reason on how to score the aspect 1",
        "aspect_1_score": 0, 
        "aspect_2_scores": [ 
            {{ "item_1_analysis": "Reason for score on checklist item 1", "item_1_score": 0 }},
            {{ "item_2_analysis": "Reason for score on checklist item 2", "item_2_score": 0 }}
        ]
        }}
        ```
        """


def main():
    print(infer("What is the capital of France?"))

    print(infer_1("What is the capital of France?", "The capital of France is Paris."))
if __name__ == "__main__":
    main()
