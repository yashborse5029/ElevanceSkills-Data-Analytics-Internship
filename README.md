\# ElevanceSkills Data Analytics Internship



\## Project Overview



This project was developed as part of the Data Analyst Internship at ElevanceSkills Technology Private Limited.



The project focuses on analysing Google Play Store application data and presenting the results through an interactive Streamlit dashboard. The dashboard combines data cleaning, filtering, aggregation and interactive Plotly visualizations to address six assigned analytical tasks.



\## Project Objectives



The main objectives of this project are to:



\- Analyse Google Play Store application data.

\- Apply multiple data-cleaning and filtering conditions.

\- Create interactive data visualizations using Plotly.

\- Analyse application ratings, reviews, installs, size and other attributes.

\- Implement time-based dashboard visibility according to the assigned task requirements.

\- Present analytical results through a single interactive dashboard.

\- Develop practical skills in Python-based data analytics and visualization.



\## Technologies Used



\- Python

\- Pandas

\- Streamlit

\- Plotly

\- PyTZ

\- CSV datasets



\## Datasets



The project uses the datasets provided for the internship/training project.



\### Main datasets



\- `Play Store Data.csv` — Google Play Store application information.

\- `User Reviews.csv` — User review and sentiment-related information.

\- `all.csv` — Country and ISO reference information used as supporting geographic data.



The datasets are loaded and processed using Python and Pandas before being used in the dashboard.



\## Dashboard Tasks



\### Task 1 — App Size vs Average Rating



A bubble chart is used to analyse the relationship between application size and average rating.



Key features include:



\- App size on the X-axis.

\- Average rating on the Y-axis.

\- Bubble size representing installs.

\- Rating, review, install and sentiment-based filtering.

\- Category-based filtering.

\- Game category highlighting.

\- Required multilingual category labels.

\- Dashboard visibility restricted to 5:00 PM–7:00 PM IST.



\### Task 2 — Global Category Install Analysis



An interactive Plotly choropleth visualization is used to present category-level install analysis.



Key features include:



\- Selection of the top five categories.

\- Exclusion of categories beginning with A, C, G or S.

\- Identification of categories exceeding one million installs.

\- Interactive geographic visualization.

\- Category-level install comparison.

\- Dashboard visibility restricted to 6:00 PM–8:00 PM IST.



\### Task 3 — Total Installs Over Time



A time-series visualization is used to analyse install trends across application categories.



Key features include:



\- Category-wise time-series analysis.

\- B, C and E category filtering.

\- Review-based filtering.

\- Application-name restrictions.

\- Multilingual category labels.

\- Month-over-month growth analysis.

\- Identification of periods where install growth exceeds 20%.

\- Dashboard visibility restricted to 6:00 PM–9:00 PM IST.



\### Task 4 — Cumulative Installs by Category



A stacked area visualization is used to analyse cumulative install trends across selected categories.



Key features include:



\- Rating-based filtering.

\- Review-based filtering.

\- Application-name filtering.

\- Application-size filtering.

\- T and P category filtering.

\- Multilingual category labels.

\- Month-over-month growth analysis.

\- Highlighting of growth periods exceeding 25%.

\- Dashboard visibility restricted to 4:00 PM–6:00 PM IST.



\### Task 5 — Rating and Review Comparison



A grouped bar chart is used to compare average ratings and total review counts for the top application categories.



Key features include:



\- Top 10 categories by installs.

\- Average rating comparison.

\- Total review count comparison.

\- Rating and size filters.

\- January update filtering.

\- Interactive category comparison.

\- Dashboard visibility restricted to 3:00 PM–5:00 PM IST.



\### Task 6 — Free vs Paid Application Analysis



A dual-axis visualization is used to compare average installs and revenue-related metrics between free and paid applications.



Key features include:



\- Top three application categories.

\- Free vs paid comparison.

\- Install threshold filtering.

\- Revenue threshold filtering.

\- Android version filtering.

\- Application size filtering.

\- Content-rating filtering.

\- Application-name length filtering.

\- Interactive dual-axis visualization.

\- Dashboard visibility restricted to 1:00 PM–2:00 PM IST.



\## Dashboard Features



The application provides:



\- Interactive Streamlit interface.

\- Interactive Plotly charts.

\- Data filtering and aggregation.

\- KPI summary cards.

\- Hover-based chart information.

\- Category-wise analysis.

\- Time-based visualization availability.

\- Multiple analytical views within one integrated dashboard.

## Live Dashboard

[Open the deployed Streamlit Dashboard](https://elevanceskills-data-analytics-internship-59wzmf3vtpotxeadcjq3z.streamlit.app/)

\## Project Structure



```text

ElevanceSkills-Data-Analytics-Internship/

│

├── app.py

├── requirements.txt

├── README.md

│

├── Play Store Data.csv

├── User Reviews.csv

├── all.csv

│

└── REPORT/

&#x20;   └── ElevanceSkills_Data_Analytics_Internship_Report.pdf


