# CSC-410-Final-Project

Start your repository README with a short proposal. 

Describe your user, what they are trying to do, and what makes that difficult today. 
-----------------------------------------------------
User is an engineering student in college trying to find a reliable AI quiz builder, but because of the complexity of the content, AI often produces wrong answers. What makes it difficult is the lack of resources for creating relevant engineering problems through an agent. 

Walk through one example showing what the user enters and how they use the AI model’s output to complete the task. 
-----------------------------------------------------
The user uploads textbook sections, class notes, and their own notes to the AI, as well as a prompt for creation of a study guide based on this content. The user then uses the AI's output to have an interactive test set/problem set, with multiple choice, true false, and problems.

List the cloud resources your workflow depends on. 
---------------------------------------------------------------------------------
-m AWS EC2 instances running the web frontend, database backend, and vLLM backend
-m Private database and vLLM backends
-Proper setup of security groups for private and public internet access

Explain what capability those resources provide and what the user would lose, or what would be difficult to provide locally, without them.
-------------------------------------------------------------
AWS EC2 instances
Private database and vLLM backends
Security groups and networking



# Practice quiz builder. 
Main project idea

A user uploads a lesson from a computer science class. 

The model drafts practice questions with an answer and a supporting passage for each. 

The user reviews the questions and saves a quiz for a future session.
