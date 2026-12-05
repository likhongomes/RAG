## How to run this program:

To run this program, follow these steps:
1. Clone the repository to your local machine using the command:
   ```
   git clone git@github.com:likhongomes/RAG.git
   ```
2. Navigate to the project directory:
   ```
   cd RAG
   ```
3. Install the required dependencies using uv:
   ```
   uv add numpy requests neo4j
   ```
4. To run the following command to setup the environment variables:
   ```
   export NEO4J_USERNAME="neo4j"
   export NEO4J_PASSWORD="neo4j_password"
   ```
5. Run the command below to pull the container image for the Neo4j database. This is using Apple Containers, if you want to use Docker, you can change it accordingly:
   ```
   container image pull docker.io/library/neo4j:5.26
   ```
6. Start the Neo4j database container using the command:
   ```
   container run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/neo4j_password docker.io/library/neo4j:5.26
   ```
4. Run the program using the command:
   ```
   uv run main.py