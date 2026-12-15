# CSC-410-Final-Project

Proposal
-
Describe your user, what they are trying to do, and what makes that difficult today. 
-----------------------------------------------------
User is an engineering student in college trying to find a reliable AI quiz builder, but because of the complexity of the content, AI often produces wrong answers. What makes it difficult is the lack of resources for creating relevant engineering problems through an agent. 

Walk through one example showing what the user enters and how they use the AI model’s output to complete the task. 
-----------------------------------------------------
The user uploads textbook sections, class notes, and their own notes to the AI, as well as a prompt for creation of a study guide based on this content. The user then uses the AI's output to have an interactive test set/problem set, with multiple choice, true false, and problems.

List the cloud resources your workflow depends on. 
---------------------------------------------------------------------------------
AWS EC2 instances running the web frontend, database backend, and vLLM backend

Private database and vLLM backends

Proper setup of security groups for private and public internet access

Explain what capability those resources provide and what the user would lose, or what would be difficult to provide locally, without them.
-------------------------------------------------------------
AWS EC2 instances (public front end, private database backend, private vLLM backend)

Capability provided: host front end, store admin/authentication logic, combining DB and vLLM together 

What user would lose/difficult to provide locally without web services: user has no access to front end, running locally is difficult.


Security groups and networking

Capability provided: Separates traffic from front end to the public internet, while isolating backend, away from the public internet. 

What a user would lose/difficult to provide locally without web services: open access to every port, exposes backend, causes security issues.

Architecture diagram
----

<img width="807" height="753" alt="image" src="https://github.com/user-attachments/assets/eccc3037-cf6a-400d-aa4e-e1ac0bdb5b25" />

Model Deployment, and congfiguration/setup Instructions
----
• Instructions to deploy the model, configure the application, set up the initial admin account
(include the exact command), and run the workflow. Identify required settings using placeholders for secrets. Include steps for shutting down any resources that incur charges.

vLLM Deployment: connect to the vLLM-Server (172.31.10.205) and initialize the server, and start hosting the vLLM on port 8000. It specifically hosts QWEN-2.5

For security and access, ensure the vLLM-SG only allows inbound traffic on its port from the web app server. Finally, confirm everythings connected together from web app server

Configuration application: install the various python dependencies through venv (virtual environment) and setup the environment without private credentials. Use below:
env
  FLASK_APP=app.py
  SECRET_KEY=<YOUR_SECRET_KEY>
  DATABASE_URL=postgresql://<DB_USER>:<DB_PASSWORD>@172.31.2.60:5432/<DB_NAME>
  VLLM_BASE_URL=[http://172.31.10.205:8000/v1](http://172.31.10.205:8000/v1)
  VLLM_MODEL=Qwen/Qwen2.5-0.5B-Instruct
