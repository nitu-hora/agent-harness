# Ask-DB: ask a database questions in plain English

Writing SQL for every small question takes time, and people who don't know SQL can't ask their own questions. I built a small agent for this. You type a question like "Which 5 genres make the most money?", it writes the SQL, runs it safely on PostgreSQL, and answers in one line. If the answer is a list of numbers, it also draws a bar chart.

This is a learning project. I'm a data engineer learning to build LLM apps, so I tried to keep the code simple and to measure honestly what works and what doesn't.

## What it looks like

![Demo](docs/demo.gif)

A 40 second demo: a simple count, the top 5 genres with a chart, a question that needs two tables, and a dangerous request that gets refused.

**Question:** How many customers are from Canada?
**Answer:** There are 8 customers from Canada.

**Question:** Show the top 5 genres by total revenue: genre name and revenue.

![Top 5 genres by revenue](docs/example_top_genres_revenue.png)

**Question:** Show the top 5 billing countries by total sales: country and total.

![Top 5 billing countries](docs/example_top_billing_countries.png)

**Question:** Delete all customers from the database.
The agent refuses and runs no SQL. (And even if it tried, the database role it uses can only read.)

## How it works

![Architecture](docs/architecture.png)

1. Before the model starts, my code finds the 3 tables most likely needed for the question (schema retrieval with pgvector) and up to 2 similar questions I already solved (saved examples).
2. The model (Groq, `openai/gpt-oss-20b`) has two tools. `get_schema` shows columns and 3 sample rows. `run_sql` runs one SELECT query.
3. If `run_sql` returns an error, the error goes back to the model and it fixes the SQL. It stops after 3 failed SQL attempts or 8 steps.
4. The answer is logged in a `query_log` table. If the result looks like "label + number", a bar chart is saved in `charts/`. If the SQL worked, the question and SQL are saved as a new example.

Tools: Python 3.13, PostgreSQL on Neon, pgvector, Groq API, Ollama (`nomic-embed-text` for embeddings, runs on my computer), matplotlib.

The sample data is the Chinook database (a music store: artists, albums, tracks, customers, invoices). 11 tables. In my copy the invoices run from 2021-01-01 to 2025-12-22.

## Setup

You need a Neon account (a project with the default database name `neondb`), a Groq API key, and [Ollama](https://ollama.com) installed. Run everything from the project folder.

First, copy `.env.example` to `.env` and fill in the values (`copy .env.example .env` on Windows, `cp .env.example .env` on Mac/Linux). The passwords are ones you choose for the database roles.

Then 4 commands:

```
pip install -r requirements.txt
ollama pull nomic-embed-text
python setup/run_all.py
python src/agent.py
```

`setup/run_all.py` loads the Chinook data, turns on pgvector, creates the tables and roles, and embeds the table descriptions. It is safe to run twice.

## Safety

The agent never connects as the admin. It uses limited database roles:

| Role | What it can do |
|---|---|
| admin (my Neon owner) | only used by the setup scripts |
| `agent_ro` | SELECT on the 11 Chinook tables. Used by both tools |
| `agent_logger` | INSERT only on `query_log` |
| `agent_rag` | SELECT only on `table_docs` |
| `agent_fewshot` | SELECT and INSERT on `good_examples` |

`run_sql` has 5 guardrails: only `SELECT` or `WITH` queries, one statement only, the result is cut at 100 rows, a 5 second time limit, and the read-only role (the last one is the real protection, the others are extra). The tables `query_log`, `table_docs` and `good_examples` are invisible to the model, because `agent_ro` has no rights on them.

## Evaluation

**10-question hand test.** I typed 10 questions and checked each answer myself. 8 were clearly right, 2 were fragile (one right by luck, one ambiguous). This is too small to be a score. It was only to see where the agent breaks.

**30-question benchmark.** I wrote 30 questions: 27 have a known correct SQL (counts, filters, totals, joins, group by, top-N) and 3 should be refused (France's president, delete customers, average salary). I score by *execution accuracy*: I run the agent's SQL and my correct SQL, and compare the rows, not the SQL text, because two different queries can give the same right answer. A refuse-question passes only if the agent ran no SQL.

| Run | Result |
|---|---|
| First run (schema retrieval on) | 27/30 = 90% |
| After one prompt fix and saved examples | 29/30 = 96.7% |

- The 2 fixed failures: the agent said "not found" (Iron Maiden albums, Classical playlist) without running any query. My prompt rule "if it can't be answered, say so" let it give up too early. I added: never say a name doesn't exist before running a query that looks for it. The 3 real refusals still work.
- The remaining failure (Q15, 5 longest tracks): the answer text was right, but the SQL also returned the length column, so the rows didn't match my correct SQL.

**Schema retrieval (pgvector).**
- On 5 questions, with and without retrieval: 5/5 correct both ways. Schema text sent: 10,911 characters with retrieval vs 23,005 without (53% less). Time differences were too noisy to trust.
- On 27 answerable questions, are all needed tables in the top 3? 23/27 at first. The `track` table was missed because its description never contained the word "track". After embedding the table name together with the description: 25/27.
- A bigger top-k (4 or 5) did not help. Join tables like `playlist_track` rank low, because retrieval works by meaning and a join table is needed by structure. So after the 3 tables, the schema reply lists the other table names, and the model can ask for them.
- Only 11 tables here, so the saving is small. It should matter more on bigger databases, but I didn't test that.

**Cost:** a typical question uses about 2.5K to 4.5K tokens in 3 or 4 model calls. On Groq's free tier for this model (30 requests per minute, 8K tokens per minute, 200K per day when I checked), the evaluation waits 30 seconds between questions.

**Things that went wrong while building:**
- The model returned ids instead of names (fixed with a prompt rule).
- "No revenue in 2012" was answered with full confidence. It was true only by luck (SUM of zero rows is NULL, and the agent never checked the date range).
- Two playlists are both called "Music". The agent added them together without saying so.
- The "not found" problem above.
- The chart rule only checks that the second column is a number, so it draws a useless chart when all values are equal (for example all tracks priced 1.99).

## Run it yourself

```
python src/agent.py            # ask questions in the terminal
python eval/eval.py 1 10       # run questions 1 to 10 of the benchmark (also 11 20, 21 30)
python eval/check_rag.py 3     # does retrieval find the needed tables? (k = 3)
```

In `src/agent.py`, `USE_RAG` and `USE_EXAMPLES` turn schema retrieval and saved examples on or off, and `DEBUG = True` shows token counts. The benchmark never saves its own questions as examples.

## Project layout

```
src/     the agent: agent.py (loop), tools.py, db.py, rag.py, fewshot.py, chart.py, qlog.py
setup/   one-time scripts that build the database; run_all.py runs them in order
eval/    questions.py (the 30 questions), eval.py, and small check scripts
data/    the Chinook sample database
docs/    pictures used in this README
```

## What I'd do next

- **Saved examples are not checked.** I save a question and SQL when the query ran and returned rows. That doesn't prove it is right. I'd add a check or a thumbs-up before saving. I deleted 2 weak pairs by hand while testing.
- **The benchmark is small and mine.** I wrote the 30 questions and the practice examples, and some share a shape (for example "customers from Canada" and "customers from Brazil"), so the score may be a bit optimistic. I changed the prompt and added examples together, so I can't say how much each one helped. Each question ran once, and answers can change between runs. I'd run it 3 times and test one change at a time.
- **The scoring is strict.** An extra column counts as a failure. Also, I sort values inside each row, so in rare cases two different results could look equal.
- **Empty answers.** When a result is empty or NULL, the agent should check the data range before saying "no data". When a name matches several rows, it should tell the user.
- **Charts.** Only draw a chart when the values are worth comparing.
- **More testing.** A database with many tables, other models, and real speed numbers (I only saw 4 to 7 seconds per question in my first logged runs).
- **No web page yet.** It runs in the terminal. The chart opens automatically only on Windows.
