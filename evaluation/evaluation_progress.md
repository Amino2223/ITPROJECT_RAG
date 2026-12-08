RAG Evaluation – Progress Report

1. Evaluation Dataset Preparation

• Prepared a test dataset containing 20 questions and corresponding expected answers.
• Questions were designed based on the 20 source documents in the knowledge base.
• Each question is associated with its corresponding source document.
• Stored the dataset in JSON format for future automated evaluation.

2. Dataset Classification

The questions are classified based on the processing status of their source documents:

• Text available: Documents can be processed using the current text extraction pipeline.
• Needs OCR: Scanned PDF documents require OCR processing.
• Unsupported format: Documents that are not currently supported by the loading pipeline.
• Content verification: Answers that require further verification against the original source documents.

3. Current Progress

• Completed the preparation of 20 test questions and expected answers.
• Created a structured JSON dataset.
• Identified documents requiring OCR and additional format support.
• Evaluation implementation and retrieval performance testing are still in progress.

4. Next Steps

1. Verify expected answers against the original documents.
2. Complete OCR processing for scanned PDF documents.
3. Implement automated retrieval evaluation.
4. Compare retrieval performance across different chunking configurations.
5. Evaluate answer accuracy and relevance.