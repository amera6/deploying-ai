#### **Overview**
- **Objective**: Thoughtful application of logistic regression.
- Topics: Recap of GLM framework, logistic regression’s pros/cons, alternatives to logistic regression, and direct estimation of risk differences.
#### **What are GLMs?**
- flexible generalization of ordinary linear regression for response variables that have non-normal distributions
#### **Key Components of GLMs**
1. **Random Component**:
   - Specifies the response variable  Y  and its probability distribution.
   - Examples:
     - **Normal distribution**: $\mu = 0, \sigma^2 = 1$ (continuous - ex., height)
     - **Binomial distribution**: $\mu = np, \sigma^2 = np(1-p)$ (binary - ex., death)
     - **Poisson distribution**:  $\mu = \lambda, \sigma^2 = \lambda$ (count - ex., # visits)
2. **Systematic Component**:
   - Defines predictors  X in the linear predictor:
     $Y = \alpha + \beta_1 x_1 + \beta_2 x_2 + \dots + \beta_k x_k$
3. **Link Function**:
   - Links the response $\mu$ to the linear predictor through a function $g(\cdot)$:
     $g(\mu) = \alpha + \beta X$
#### **Common GLMs**
- **Normal**:  $\mu = \alpha + \beta X$
- **Logistic**:  $\log\left(\frac{P}{1-P}\right) = \alpha + \beta X$
	- see [[Archives/Fall 2024/Categorical/Study Notes/Logistic Regression|Logistic Regression]]
- **Poisson**: $\log(\mu) = \alpha + \beta X$
	- see [[Poisson Regression]]


```ad-hint
title: Potential T/F
- GLMs are generalized ordinary linear regression for non-normally distributed **response** variables
- linear combination of the predictors is called the linear predictor
- The link function links the response  $\mu$ to the **linear** predictor
```
---

### **Logistic Regression**
- **Strengths**:
  - Stable logit function.
  - Widely applicable (case-control, cross-sectional).
  - Odds Ratio (OR) approximates Relative Risk (RR) for rare outcomes.
  - Handles multivariable adjustments well.

- **Limitations**:
  - OR overestimates RR for common outcomes (>10% prevalence).
  - Misinterpretation of OR as RR is common.

---

### **Alternatives to Logistic Regression**
#### **Austin PC Predicted Probabilities**
- Can calculate probabilities directly from the logistic model provided it is generated from a cohort study
- Example:
	$$π(x) = \frac{exp(α + \beta_{1}X_{1}+\beta_{2}X_{2})}{1+ exp(α + \beta_{1}X_{1} + \beta_{2}X_{2})}$$
	- where
		- $\alpha$ = intercept, $\beta_{1}$ = HBP, $\beta_{2}$ = age 
	- if $\alpha$ = -4.9243, $\beta_{1}$ = 0.7066, $\beta_{2}$ = 0.0493 - what is the probability that a 47 year old with HBP develops CHD?
		-  $\pi(x=1) = 0.130, \quad \pi(x=0) = 0.0687$
		-   $RR = \frac{\pi(x=1)}{\pi(x=0)} = \frac{0.130}{0.0687} = 1.89$
		- A 47-year-old with high blood pressure is 1.89 times more likely to develop heart disease compared to one without HBP, adjusted for age

#### **Zhang and Yu Formula for Adjusting OR to RR**
- $RR = \frac{OR}{(1 - P_0) + (P_0 \times OR)}$
	- $P_0$: Baseline probability.
- **Pros**: Easy to use
- **Cons**: Ignores covariates and confounding (overestimates RR), prone to bias in multivariate analyses. Underestimates CIs
#### **Log-Binomial Regression**:
- Models the probability of an event directly
- **Pros**: Suitable for binary outcomes, naturally approx. binomial distribution, small SEs
- **Cons**: May fail to converge in some cases -> need to increase iterations or use modified Poisson 
``` SAS
Proc genmod data = DATA descending;
	model OUTCOME = EXPOSURE / dist = binomial link = log;
	estimate 'Beta' EXPOSURE 1 0/ exp;
	title 'Log Binomial Regression';
run;
```

- ! BE CAREFUL, this is NOT the same as using a logit link and binomial distribution, the logit link is just the regular binomial logistic regression

#### **Poisson Regression**:
- Effective for count data or binary outcomes.
- **Pros**: Good approx. to binomial distribution when N is large and the outcome is rare
- **Cons**: CIs tend to be too wide (conservative), also estimates probabilities greater than 1 when the outcome is common; not a good approx. if outcome is not rare or N is small
-  Use **robust variance estimators** to correct confidence intervals.
``` SAS
Proc genmod data = DATA descending;
	model OUTCOME = EXPOSURE / dist = poisson link = log;
	estimate 'Beta' EXPOSURE 1 0/ exp;
	title 'Poisson Regression';
run;
```
#### **Modified Poisson Regression**:
- Incorporates robust error terms to address misspecification of binary data.
- this 'sandwich' estimator relaxes the assumption of poisson distribution
- provides consistent estimates of covariance matrix
- **Pros**: Good approx. to binomial distribution when N is large. Small SEs
- **Cons**: May estimate probabilities greater than 1
``` SAS
Proc genmod data = DATA descending;
	class id;
	model OUTCOME = EXPOSURE / dist = poisson link = log;
	repeated subject = id/ type = unstr;
	estimate 'Beta' EXPSOURE 1 -1/ exp;
	title 'Poisson Regression Robust Variance';
run;
```
- you get the robust errors variance by using the `REPEATED` statement and `SUBJECT=` option to specify the identifier, even if there is only ONE observation per participant
#### **Cox Regression**:
- Common for time-to-event (survival) analysis.
- Pros: Good approx. to binomial distribution
- Cons: Does not estimate probabilities (no intercept) 
``` SAS
data talk;
	set talk;
	time = 1;
run;

proc phreg data = talk;
	model time*hbp(0) = over/ rl;
run;
```

---

### **Direct Risk Difference Estimation**
- Tools for estimating **Risk Differences**:
- Log-binomial or Poisson models with **identity link**.
	- with the identity link, the estimate is directly interpretable
- $\text{NNT} = 1 / \text{ARR}  \quad\text{ where, ARR} = \text{CER} - \text{EER}$
- we can run a log-binomial, poisson, and modified poisson with the identity link to the RD - directly interpretable
``` SAS
Proc genmod data = alt descending;
	model hbp = over/ link = identity dist = bin;
	weight count;
Run;
```
- & NOTE: for an intercept only binomial model with identity link, the intercept estimate gives you the direct the average/proportion of ppl with the outcome of interest (no need to exp)
- for a binomial model with a log link, the intercept only model yields an intercept estimate that can be exponentiated to get the average/proportion of ppl with the outcome

```ad-hint
title: Potential T/F
- Population Attributable Fraction and Etiologic Fraction are based designed on Risk, not Odds
- If OR are used instead of RR, PAF and EF may be inflated
- NNTs are always rounded up to the nearest whole number
```
---

### **Key Considerations**
#### **1) For Cohort or Randomized Controlled Trials (RCTs):**
- In short: 
	- Prefer direct RR estimation methods.
	- Avoid interpreting OR as RR without correction.
- **If alternative regression methods are not feasible:**
  1. Use Zhang and Yu’s approximation (with awareness of limitations).
  2. Calculate probabilities directly from the logistic regression model.
  3. Interpret the Odds Ratio (OR) as OR, not as Relative Risk (RR).
- **If alternative regression methods are feasible:**
  1. Use **Log-binomial regression**.
  2. Apply **Modified Poisson regression** (with robust variance estimators).
  3. Consider **Ordinary Poisson regression** or **Cox regression**.
  4. For Poisson or Cox regression, **Negative binomial regression** can also be used.
#### **2) For Cross-Sectional Studies:**
- In short:
	- OR approximates the prevalence ratio but should not be interpreted as RR.
- Follow the same steps (A and B above), but:
	- Do not call the measure "Relative Risk" (RR).
	- Instead, refer to it as the **Prevalence Ratio (PR)**.
### Uses of Logistic Regression
- **Case-Control Studies:**
  - Logistic regression is well-suited because relative risk cannot be directly estimated.
- **Cohort or Cross-Sectional Studies:**
  - The **Odds Ratio (OR)** serves as:
    - A **surrogate** for RR (in cohort studies).
    - A **prevalence rate ratio** (in cross-sectional studies).
    - A **direct measure of odds**.
- **Limitations of OR:**
  - OR tends to be biased (usually upwards) when the outcome is common (frequency >10% or >20%).
- **Recommendations:**
  - Explore **alternative methods** or transformations of OR estimates.
  - Consider Rothman’s critique (e.g., OR may not be ideal for cohort studies). 
### **Resources and Tools**
- Statistical codes in SAS, Stata, SPSS, and R are available for implementing GLMs and alternatives.

| **Distribution<br>Random Component** | **DIST=**                | **Default<br>Link**            | Also Allows                         |
| ------------------------------------ | ------------------------ | ------------------------------ | ----------------------------------- |
| Normal                               | `GAUSSIAN\G\NORMAL\N`    | Identity (ID)                  |                                     |
| Binomial                             | `BINOMIAL\BIN\B`         | Logit                          | Log-binomial (LOG)<br>Identity (ID) |
| Multinomial                          | `MULTINOMIAL\MULTI\MULT` | Cumulative<br>Logit (CUMLOGIT) | Generalized Logit<br>(GLOGIT)       |
| Poisson                              | `POISSON\POI\P`          | Log                            | Identity (ID)                       |
| Negative<br>Binomial                 | `NEGBINOMIAL\NEGBIN\NB`  | Log                            | Identity (ID)                       |


| **Model**                                                       | **Dependent Variable** | **Distribution**  | **Link** | **Measure of Effect**                                         |
| --------------------------------------------------------------- | ---------------------- | ----------------- | -------- | ------------------------------------------------------------- |
| Linear<br>$\mu = \alpha+\beta X$                                | Continuous             | Normal            | Identity | Beta                                                          |
| Logistic<br>$\log\left(\frac{P}{1-P}\right) = \alpha + \beta X$ | Binary                 | Binomial          | Logit    | $\exp(\beta) = \text{Odds Ratio (OR)}$                        |
| Log-binomial<br>$\log\left(P\right) = \alpha + \beta X$         | Binary                 | Binomial          | Log      | $\exp(\beta) = \text{Risk Ratio (RR), Prevalence Ratio (PR)}$ |
| Poisson<br>$\log\left(\mu\right) = \alpha + \beta X$            | Count (or binary)      | Poisson           | Log      | $\exp(\beta) = \text{RR (Rate Ratio with offset), PR}$        |
| Negative Binomial<br>$\log\left(\mu\right) = \alpha + \beta X$  | Count (or binary)      | Negative Binomial | Log      | $\exp(\beta) = \text{RR (Rate Ratio with offset), PR}$        |
| “Log-binomial”<br>$P = \alpha + \beta X$                        | Binary                 | Binomial          | Identity | Beta = Risk Difference (RD), Prevalence Difference (PD)       |
| Poisson<br>$\mu=\alpha+\beta X$                                 | Binary                 | Poisson           | Identity | Beta = RD, PD                                                 |


### Examples

| Overweight | HBP at f/u<br>(YES) | HBP at f/u<br>(NO) | Total |
| ---------- | ------------------- | ------------------ | ----- |
| Yes        | 49                  | 37                 | 86    |
| No         | 644                 | 2424               | 3068  |
| Total      | 693                 | 2461               | 3154  |
``` SAS
proc freq data = talk;
	tables over*hbp / nopercent nocol relrisk;
run;
```

- ? What is the OR and RR for those who are classified as overweight at baseline?
	- $OR = \frac{\frac{49}{37}}{\frac{644}{2424}}=\frac{49 \times 2424}{37 \times 644}=4.99$
	- $RR = \frac{\frac{49}{86}}{\frac{644}{3068}}= 2.71$
	- you get the same OR by running a logistic regression, and you get the same RR when running a log-binomial, Poisson, and Poisson with robust variance
``` SAS
Proc logistic data = talk descending;
	model hbp = over;
	title 'Logistic Regression'
run;
/* Exp(beta) = 4.9847 */

Proc genmod data = talk descending;
	model hpb = over/ dist = binomial link = log;
	estimate 'Beta' over 1 -1/ exp;
	title 'Log Binomial Regression';
run;
/* Exp(beta) = 2.7144 (2.2311 - 3.3023) */

Proc genmod data = talk descending;
	model hbp = over / dist = poisson link = log;
	estimate 'Beta' over 1 0/ exp;
	title 'Poisson Regression';
run;
/* Exp(beta) = 2.7144 (2.0301 - 3.6292) */

Proc genmod data = talk descending;
	class id;
	model hpb = over/ dist = poisson link = log;
	repeated subject = id/ type = unstr;
	estimate 'Beta' over 1 -1/ exp;
	title 'Poisson Regression Robust Variance';
run;
/* Exp(beta) = 2.7144 (2.2311 - 3.3023) */

```


- ? What is the RD for individuals who are overweight vs. not overweight?
	- $RD = \frac{49}{86}-\frac{644}{3068}=0.3599$
	- you get the same RD
```SAS
Proc genmod data = alt descending;
	model hbp = over/ link = identity dist = bin;
	weight count;
Run;
/* Estimate for over = 0.3599*/
```