\# W6D5 - Natural Language SQL Dashboard on CRM Data



\## Project Overview

Built a CRM database analysis application using Vanna AI, SQLite,

FastAPI and Ollama. The application accepts SQL questions through

an API endpoint and returns query results.



\## Technologies Used

\- Python

\- Vanna AI

\- SQLite

\- FastAPI

\- Ollama (qwen2.5:3b)

\- SQL

\- Uvicorn



\## Database

Created a sample CRM database with three tables:

\- customers

\- leads

\- deals



Each table contains 10 sample records.



\## Vanna Training

Created five example question-and-SQL pairs to train the agent

on the CRM database schema and common analytical queries.



\## API Endpoints

\- GET /health

\- POST /cia/sql-analyst



\## Testing

Tested 10 SQL queries through the API.



All 10 queries executed successfully and returned dataframes.

The tests covered customer counts, lead status, customer deal

values, closed-won revenue, deal stages, cities, lead sources,

lead status metrics, customer deal summaries and industry analysis.



\## Current Status

\- CRM database created.

\- Five SQL training examples prepared.

\- FastAPI application configured.

\- Health endpoint verified.

\- 10 SQL queries executed successfully.

