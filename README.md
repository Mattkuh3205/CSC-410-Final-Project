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


vLLM Deployment: connect to the vLLM-Server (172.31.10.205) and initialize the server, and start hosting the vLLM on port 8000. It specifically hosts QWEN-2.5
commands:
  vllm serve Qwen/Qwen2.5-0.5B-Instruct --host 0.0.0.0 --port 8000 - for connection to VLLM server

  Ensure connectivity from web-app-server: curl http://172.31.10.205:8000/v1/models

For security and access, ensure the vLLM-SG only allows inbound traffic on its port from the web app server. Finally, confirm everythings connected together from web app server

Setting up the web app:
Configuration application: install the various python dependencies through venv (virtual environment) and setup the environment without private credentials. Use below:

FLASK_APP=app.py
FLASK_SECRET_KEY=<YOUR_FLASK_SECRET_KEY>
DB_HOST=172.31.2.60
DB_PORT=5432
DB_NAME=<DB_NAME>
DB_USER=<DB_USER>
DB_PASSWORD=<DB_PASSWORD>
VLLM_URL=http://172.31.10.205:8000
VLLM_MODEL=Qwen/Qwen2.5-0.5B-Instruct

-----------------------

cd /opt/quiz-app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

-------------------------------



Initial Admin account setup + workflow run
--
To setup the admin account initially, connect to web app server and get into the app directory and virtual environment, and run this command:

ssh -o ServerAliveInterval=30 -i CSC-410-Final-Project-Key.pem ubuntu@3.147.103.64
cd /opt/quiz-app
source venv/bin/activate
set -a && source .env && set +a
flask create-admin

Users can then create an admin role, which is saved in the database. Users can then enter their credentials as admin in the web app.

Workflow Instructions
--
Sign in as an admin and create a regular account

In a different browser, sign as the newly created account and create/save a result from the model, and log out

Log back in as the regular user, and ensure that the chat results are still saved. 

Ensure that regular users do not have admin roles, check on each newly created account. Log in as admin, create a couple of accounts, then log out. Log into those new accounts in separate sessions, and ensure that no admin roles are available, and create and save chat logs. 

If a user would attempt to create new accounts as an admin through the developer pane, they would be met with a 403 error. This is to confirm that regular users can't "hack" your website and have the same privileges as the admin. Go to then delete that user, and ensure that their login info fails each time. 

vLLM Trace: This can be done in two ways. The simplest is just to put in a chat request and time how long is took. For example, mine took around 76 seconds. 
A formal way of doing this is send a post request from the web app server to vLLM, and the result from this was around 30 seconds


Shutdown steps
--
In the EC2 console, for shutdown of this deployment, after the project is graded, go into AWS EC2 and Security groups, and terminate each instance/SG in order to stop charges, and confirm that each is terminated.

Design decisions
--
For this project, one of the design decisions I decided to choose was not to use a custom VPC for this project. I have been able to work with custom VPC's before, and they are frustrating to setup and get working properly. Additionally, the choice of not using custom VPC's and having 3 separate instances creates an easy way to manage each security group and connections. Instead, I went with the default VPC for this project.

AI Tool disclosure
--
AI was used in this project to create the boilerplate code for the front end GUI, and app.py, which is the backend API. The backend API essentially connects the frontend and DB server, and the data with it. Namely, it helps with and stores session security, differentiates between users (regular vs admin) and generating/saving quizzes generated. The backend API did require a LOT of manual coding though, even with boiler plate. I used some of what we learned in class for this part. The other "code" to address that AI helped with was quiz app service, and nginx. I wanted to implement these within this project, and I prompted the AI to first teach what I needed, then I created the code from what I learned, and filled in what I needed.


