### 1. **Data Cleaning Overview**
- **Data cleaning** is an essential step in ensuring data is usable, reliable, and ready for analysis. It involves fixing issues with the data such as errors, missing values, outliers, and ensuring the data is properly formatted and coded.
### 2. **Steps in Data Analysis** (Slide 6)
Data cleaning involves a structured approach to understanding and refining the dataset:
#### a) **Step 1: Get to Know Your Data (Cleaning)**
This step focuses on the fundamental understanding of your dataset:
- **Data Source**: Identify where the data comes from (e.g., survey, administrative data).
- **Variables**: Determine which variables are included, how they were collected, and how complete they are.
- **Measurement and Collection Methods**: Are the variables actively or passively collected?
- **Data Completeness**: Identify the completeness of each variable and check for outliers or implausible values (e.g., age, weight, or inconsistent values like premenopausal women taking hormone replacement therapy).
- **Coding and Classification**: Understand how variables are coded (e.g., categorical or continuous) and whether re-coding is necessary.
- Key task: **Visualizing distributions** of both continuous and categorical variables to identify any patterns or anomalies.
##### Handle Missing Data
Missing data is a critical issue in data analysis. The approach to handling it depends on the type of missing data and its extent:
- **Types of Missing Data**:
  - **Participant refusal**: Did they skip certain questions?
  - **Unavailable information**: Was the data not recorded (e.g., in medical records)?
  - **Skip patterns**: Were some questions skipped intentionally due to the questionnaire’s structure?
- **Approaches to Handling Missing Data**:
  - **Legitimize the missing category**: Re-code certain missing values (e.g., mark missing values as “9999” and then handle them systematically).
  - **Skip Patterns**: Adjust values in cases where the missing information is due to a questionnaire’s design (e.g., assuming "no" or "absent" for skipped questions).
  - **Imputation**: More advanced techniques like multiple imputations can be used but are beyond the course's scope.
In SAS, missing values are indicated by a dot (**.**), and failing to account for missing data can reduce the sample size unintentionally.
##### **Documenting Data Cleaning** (Slide 20)
- **Systematic Data Cleaning**: Ensure all steps are carefully justified and documented within the code (e.g., in SAS).
- **Transparency**: Any person reviewing your work should be able to reproduce your results using your cleaning code. Document corrections clearly and explain the rationale behind re-coding or handling missing data.
##### **Handling Variables for Analysis** (Slides 21–22)
- **Coding Rules**: Establish coding rules during data collection. For instance, deciding in advance how missing or unexpected values will be treated (e.g., "0" for absent and "1" for present).
- **Post-coding and Re-coding**: Handling free-text responses (e.g., standardizing various ways people may describe where they got vaccinated).
- **Preparing for Data Analysis**:
  - **Ensure consistent variable names**: Intuitive variable names and clear formats (e.g., `bmi`, `bmi_c` for categorized BMI, and `bmi_d` for derived BMI) simplify the process.
  - **Check the final sample size**: Especially important in accounting for missing data (use the SAS log to confirm).
#### b) Step 2:**Look at the data (descriptive statistics)**.
After cleaning, it’s critical to summarize the data:
- **Summarizing Continuous Variables**:
  - **proc means**: Provides the mean, standard deviation, minimum, and maximum for continuous variables.
  - **proc univariate**: Gives a more detailed summary, including quartiles and median.
- **Summarizing Categorical Variables**:
  - **proc freq**: Creates frequency tables, including cross-tabulations for contingency tables (e.g., 2x2 tables).
Example procedures:
- **proc contents**: Provides a list of all variables in the dataset.
- **proc print**: Gives a snapshot of the data to inspect.

The following code yield a frequency table for all levels of x
```SAS
PROC FREQ DATA=auto;
	TABLE x;
RUN;
```
The following code will yield a frequency table with x as the rows and y as the columns
```SAS
PROC FREQ DATA=auto;
	TABLE x*y;
RUN;
```

#### c) Step 3: Refine your research question
##### a) **Assess if the question can be answered with the data**:
- **Check if your data is sufficient** to answer your research question. If not, you may need to modify or refine the question.
- **Adjust the scope** if necessary, either narrowing it down or expanding it based on the limitations and strengths of your dataset.
##### b) **Subset your data**:
- If necessary, you might need to create subgroups or subsets of the data (e.g., focusing on certain age ranges or geographic locations) to ensure that your research question is properly addressed.
##### c) **Define the primary exposure and outcome**:
- Clearly identify the **exposure** (independent variable) and **outcome** (dependent variable) of interest in your analysis.
- **Verify how they are coded or classified**: Check whether the variables are categorical, continuous, ordinal, etc., and determine if their coding aligns with your research question. For example, is your exposure binary (yes/no), categorical (e.g., underweight/normal/overweight), or continuous (e.g., BMI as a number)?
- PECO (most focused here in class)
	- for our assignment, she recommends we focus on a primary exposure and outcome, with some consideration of mediators
	- I/E - there may be multiple variables that could be used for the exposure, you should justify why you chose what you chose (ex., adjusted, self reported, continuous, categorical)
	- C - ask which group is considered the best comparator, ideally there should be a good sample size in that group to improve statistical power
	- O - how should it be defined? How was it defined in other studies? Has definition changed over time?
##### d) **Check the distribution of exposure and outcome**:
- Look at the **distribution of the key variables** (both exposure and outcome) in the data. Are there patterns, outliers, or skewness in the distribution that could affect your analysis?
##### e) **Assess missing data**:
- Evaluate the **extent of missing data**, particularly in the primary exposure and outcome. If more than 5-10% of data is missing, this could significantly impact your analysis.
- Decide how you will handle missing data. For example, will you impute missing values, exclude certain cases, or recode missing responses?
#### d) Step 4: **Choose the Appropriate Statistical Model** (Slide 42)
Once your research question is refined and the data is ready, the next step is to select the appropriate statistical model. The choice of model depends on several key factors:
##### a) **Distribution of the Outcome Variable**:
- The choice of model is driven primarily by the **distribution of the outcome** (dependent variable). 
  - For **binary outcomes** (e.g., yes/no), logistic regression might be appropriate.
  - For **continuous outcomes** (e.g., blood pressure levels), linear regression could be the best fit.
  - For **count data** (e.g., number of visits to the hospital), Poisson regression might be needed.
##### b) **Study Design**:
- The study design (e.g., cross-sectional, cohort, or case-control) also influences the model you choose.
  - **Cross-sectional studies**: Typically use logistic regression when the outcome is binary or linear regression when it is continuous.
  - **Cohort studies**: Use survival models or time-to-event analyses.
  - **Case-control studies**: Use conditional logistic regression to account for matched data.
##### c) **Iterative Process**:
- **Model selection is not always final**: As you explore the data, it’s common to revisit your choice of model.
  - Changes in the model might occur as you discover new patterns in the data, handle missing data, or refine variable coding.
  - It's important to **document** any changes made to the model or analytical approach, ensuring transparency in your analysis.

### Additional Concepts Introduced:

#### **Conceptual Models** (Slide 6):
- A conceptual model provides a **framework** to guide the analysis by linking the exposure, outcome, and other variables (such as confounders, effect modifiers, and mediators).
- Creating a diagram (e.g., a DAG, Directed Acyclic Graph) helps visualize the relationships between variables and ensures that all relevant factors are considered in the model.
#### **Examples of Statistical Models**:
- **Logistic regression** for binary outcomes (e.g., presence or absence of a disease).
- **Linear regression** for continuous outcomes (e.g., blood pressure or BMI).
- **Survival analysis** for time-to-event data (e.g., time until heart attack occurs).
####  **Example of a Data Dictionary** (Slide 9)
A **data dictionary** helps document each variable’s description, coding, and format. Example from the slide:

| Variable  | Description         | Coding            |
|-----------|---------------------|-------------------|
| ID        | Participant ID       | Integer           |
| age       | Age at interview     | Continuous (18-100) |
| age_grp   | Age group            | 1 = 18-29, 2 = 30-39, etc. |
| sex       | Sex at birth         | 1 = Female, 2 = Male |
| C19_vax   | COVID-19 vaccine in the past year | 0 = No, 1 = Yes |
#### **Handling Missing Data in SAS** (Slides 18–19)
In **SAS**, missing values are represented as dots (.). If a variable is missing for an individual, SAS will drop those rows from the analysis unless handled carefully:
- **Options**: Use the `/missing` statement in procedures like `proc freq` to include missing values, or recode missing categories as legitimate values (e.g., `9999`).





