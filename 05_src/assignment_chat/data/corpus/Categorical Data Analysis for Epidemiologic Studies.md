### 1. Discrete vs. Continuous Variables
- **Discrete variables**: Countable values. Usually always whole numbers
- **Continuous variables**: Can take many values.
- **Probability distributions**: Specify possible values and their associated probabilities.

### 2. Distributions for Categorical Responses
- **Binomial distribution**: Two outcomes (success/failure).
- **Multinomial distribution**: More than two possible outcomes.
- **Poisson distribution**: Models count data with event rates over time or space.

### 3. Binomial Distribution
- For **n independent trials**, with success probability \( $\pi$\), the binomial distribution is:
  \[  $P(y) = \binom{n}{y} \pi^y (1 - \pi)^{n - y}$ \]
  - Mean = \( $n\pi$ \), Variance = $n\pi(1 - \pi)$.
  - Converges to normality as n increases for fixed $\pi$ 
  - Distribution is symmetric when $\pi$ = 0.5, becomes skewed at $\pi$ is too high or too low
#### Binomial Distribution Example
- **Scenario**: A fair coin is tossed three times.
- **Question**: What is the probability of getting at most 2 heads?
  - **Solution**:
    \[ $P(\leq 2 \text{ heads}) = P(0 \text{ heads}) + P(1 \text{ head}) + P(2 \text{ heads})$ \]
    Using the binomial formula for each outcome:
    \[  $P(y) = \binom{n}{y} \pi^y (1 - \pi)^{n - y}$ \]
    Where:
    - n = 3  (number of tosses)
    - $\pi$ = 0.5 (probability of heads)
  Calculation:
	\[ $P(\leq 2 \text{ heads}) = \sum_{y=0}^{2} \binom{3}{y} (0.5)^y (0.5)^{3 - y} = 0.875$ \]
  Hence, the probability of getting at most 2 heads is **0.875**.
### 4. Poisson Distribution
- Models **rare events**.
- $\pi$  = average number of events (per interval)
- y = number of occurrences of the event
	- Mean and variance are equal. The probability is:
	  $P(y) = \frac{e^{-\pi} \pi^y}{y!}$ 
- As population size \( n \) increases and/or smaller \( $\pi$ \), Poisson approximates the binomial distribution.
- Time between events is independent
- Follows an exponential distribution with a mean value (t)
	- '# of events in a defined time period (T) will follow a Poisson distribution with π=T/t
#### Poisson Distribution Example
- **Scenario**: A factory experiences an average of 1 accident per year.
- **Question**: What is the probability of exactly 2 accidents in a given year?
  - **Solution**:
    Using the Poisson formula:
    $P(y = 2) = \frac{e^{-\pi} \pi^y}{y!}$
    Where:
    - \( $\pi$ = 1 (mean number of accidents per year)
    - \( y = 2 
  - Calculation:
	  $P(y = 2) = \frac{1^2 e^{-1}}{2!} = \frac{1 \times e^{-1}}{2} = 0.1839$
  Therefore, the probability of exactly 2 accidents in a given year is **0.1839**.

### 5. Statistical Inference
- Methods include **Wald tests**, **Chi-square tests**, and **Likelihood Ratio Tests**. These tests use maximum likelihood estimates for inferences about parameters.
#### 1. **Exact Tests**
- **Definition**: Exact tests are used when sample sizes are small, and large-sample approximations (such as Wald or Likelihood Ratio tests) are unreliable.
- **Examples**: Exact Binomial and Poisson tests.
  - These tests calculate the exact probability of observing the data under the null hypothesis, rather than relying on large-sample approximations.
#### 2. **Wald Test**
- **Purpose**:  used to test hypotheses about the parameters of a statistical model
  - **Test Statistic**:
    $Z = \frac{\hat{\beta}}{SE(\hat{\beta})}$ 
    -  $\hat{\beta}$  is the estimated value of the parameter.
    - $SE(\hat{\beta})$ is the standard error of the parameter estimate.
- **Interpretation**: The Wald statistic follows a **standard normal distribution** (Z-distribution) under the null hypothesis. You compare the computed Z-value to the critical values of the normal distribution to determine whether to reject the null hypothesis.
- **Application**: The Wald test is widely used because it is simple to compute using the parameter estimates and their standard errors. However, it can be less accurate in small sample sizes or when the parameter estimate is near the boundary of the parameter space.
#### 3. **Likelihood Ratio Test (LRT)**
- **Purpose**: The Likelihood Ratio Test compares two models: one under the null hypothesis (restricted model) and one under the alternative hypothesis (unrestricted model).
  - **Test Statistic**:
    $G^2 = -2 \log \left( \frac{L_0}{L_1} \right)$
    -  $L_0$  is the likelihood of the data under the null hypothesis (restricted model).
    -  $L_1$  is the likelihood under the alternative hypothesis (unrestricted model).
- **Interpretation**: The test statistic \( $G^2$ \) follows a **Chi-square distribution** with degrees of freedom equal to the difference in the number of parameters between the two models.
- **Steps**:
  1. **Fit the null model**: Calculate the maximum likelihood estimate (MLE) of the parameter under the null hypothesis and compute the likelihood ($L_0$).
  2. **Fit the alternative model**: Similarly, compute the MLE and likelihood \( $L_1$ \) for the unrestricted model.
  3. **Compute the test statistic**: Use the ratio of these two likelihoods, and the test statistic will indicate whether the alternative model significantly improves the fit of the data.
- **Advantages**: The Likelihood Ratio Test is more reliable than the Wald test, particularly for small to moderate sample sizes or boundary parameters. It directly assesses the likelihoods, making it a robust option in various scenarios.
#### 4. **Score Test (or Lagrange Multiplier Test)**
- **Purpose**: The score test is an alternative to the Wald and Likelihood Ratio tests and evaluates the slope of the likelihood function under the null hypothesis. It uses standard errors under the assumption that the null hypothesis holds.
- **Test Statistic**: Based on derivatives of the likelihood function with respect to the parameters.
- **Asymptotic Equivalence**: For large samples, all three tests (Wald, LRT, and Score Test) have **asymptotic equivalence**. This means they provide similar results as the sample size grows large.
  - **In small to moderate samples**: The Likelihood Ratio Test and Score Test are often more reliable than the Wald test.

In summary, slide 40 presents three methods for hypothesis testing on discrete data:
- **Wald test**: Uses the ratio of the parameter estimate to its standard error and follows a normal distribution.
- **Likelihood Ratio Test (LRT)**: Compares two models based on the ratio of their likelihoods, using a Chi-square distribution.
- **Score test**: Evaluates the slope of the likelihood function under the null hypothesis, and like LRT, is more reliable in small samples.
These tests are used to evaluate the significance of model parameters, helping determine whether a simpler model fits the data as well as a more complex one.
### Hypothesis Testing 
- Test statistics are calculated as:
  \[$Z = \frac{\text{Estimate} - \text{Null Value}}{\text{Standard Error}}$ \]
  - Compare against a critical value (e.g., 1.96 for 95% confidence).

### Statistical Inference for 2 Binomial Proportions
1. **Mean**:
	$E(p) = \pi$ 
   - $\pi$ is the population proportion.
2. **Variance**:
	 $\text{Var}(p) = \frac{\pi(1 - \pi)}{n}$ 
   - \( n \ is the sample size.
3. **Standard Error (SE)**:
	$\text{SE}(p) = \sqrt{\frac{\pi(1 - \pi)}{n}}$
1. **Z-statistic**:
   - To test a hypothesis, the Z-statistic is used:
	   \[  $Z = \frac{p - \pi_0}{\text{SE}(p)}$ \]
	   - Where \( p \) is the sample proportion.
	   - \( $\pi_0$ \)is the hypothesized population proportion under the null hypothesis.
	   -  $\text{SE}(p) = \sqrt{\frac{\pi_0 (1 - \pi_0)}{n}}$  is the standard error under the null hypothesis.
5. **Confidence Interval for Binomial Proportion**:
   - The formula for a **(1 – α)% confidence interval** is:
     \[ $p \pm Z_{\alpha/2} \times \text{SE}(p)$ \]
   - Where p is the sample proportion.
   - $Z_{\alpha/2}$  is the critical value from the standard normal distribution for the desired confidence level (e.g., 1.96 for a 95% confidence interval).
   - $\text{SE}(p) = \sqrt{\frac{p(1 - p)}{n}}$  is the standard error of the sample proportion.

### Statistical Inference for Difference in Two Proportions
- To test whether two population proportions are equal, the **Z-statistic** for the difference in two proportions is calculated using the following formula: 
	$Z = \frac{(p_1 - p_2) - D}{\sqrt{\text{SE}(p_1 - p_2)}}$ 
	- Where:
		-  $p_1$ and $p_2$ are the sample proportions.
		- D is the **expected difference** between the two proportions under the null hypothesis (usually $D = 0$ if testing for equality).
- $\text{SE}(p_1 - p_2)$ is the **standard error** of the difference in proportions, given by:
	$\text{SE}(p_1 - p_2) = \sqrt{ \frac{p_1(1 - p_1)}{n_1} + \frac{p_2(1 - p_2)}{n_2} }$
	- Where:
		- $p_1$ and $p_2$ are the sample proportions.
		- $n_1$ and $n_2$ are the sample sizes for the two groups.
- To construct a confidence interval for the difference between two proportions, use the following formula:
	$(1 - \alpha)\% \text{CI} = (p_1 - p_2) \pm Z_{\alpha/2} \times \text{SE}(p_1 - p_2)$
Where:
-  $p_1 - p_2$ is the observed difference between the sample proportions.
- $Z_{\alpha/2}$  is the critical value from the standard normal distribution for the desired confidence level (e.g., 1.96 for 95% confidence).
- $\text{SE}(p_1 - p_2)$ is the standard error of the difference in proportions, as given in the formula above.



### Risk Difference
$\text{SE}(p_1 - p_2) = \sqrt{ \frac{p_1(1 - p_1)}{n_1} + \frac{p_2(1 - p_2)}{n_2} }$

### Relative Risk
- **Relative Risk (RR)**: Ratio of probabilities.
  \[  $RR = \frac{\pi_1}{\pi_2}$  \]
- RR useful in cohort and RCT
##### Standard Error for Log Relative Risk
$SE(log(RR)) = \sqrt{[\frac{1-p1}{n1p1}] + [\frac{1-p2}{n2p2}]}$
##### 95% Confidence Interval for Relative RIsk:
Large sample CI: $Log(RR) \pm z_{\frac{\alpha}{2}} \times SE(log(RR))$

### Odds Ratio
- **Odds Ratio (OR)**: Ratio of odds.
  \[ $OR = \frac{\pi_1/(1 - \pi_1)}{\pi_2/(1 - \pi_2)}$ \]
  - When the outcome is rare, OR approximates RR.
  - $OR = RR \times [\frac{1-p1}{1-p2}]$
##### Standard Error of Log Odds Ratio:
The standard error for the log of the odds ratio (OR) is given by:
$SE(\log OR) = \sqrt{ \left( \frac{1}{n_{11}} \right) + \left( \frac{1}{n_{12}} \right) + \left( \frac{1}{n_{21}} \right) + \left( \frac{1}{n_{22}} \right) }$
Where:
- $n_{11}, n_{12}, n_{21}, n_{22}$ are the cell counts from a **2x2 contingency table**.
##### 95% Confidence Interval for Odds Ratio:
To calculate the **95% confidence interval** for the odds ratio (OR), you use the following formula:
1. **Log of the odds ratio**:
	$\log OR \pm Z_{\alpha/2} \times SE(\log OR)$
   Where:
   - \( $Z_{\alpha/2}$ is the critical value for the desired confidence level (e.g., 1.96 for 95% CI).
   - SE($\log OR$) is the standard error of the log odds ratio.
2. **Exponentiate the result** to obtain the confidence interval for the OR:
    $\left( e^{\log OR - Z_{\alpha/2} \times SE(\log OR)}, e^{\log OR + Z_{\alpha/2} \times SE(\log OR)} \right)$
### 9. Chi-square Test of Independence 
- **Pearson Chi-square test** is used to compare observed and expected frequencies.
	$\chi^2 = \sum \frac{(O - E)^2}{E}$
  - Where \( O \) is observed, and \( E \) is the expected frequency under the null hypothesis.
  - With sample size n and cell counts $n_{ij}$, the values $μ_{ij}$ = $\frac{n_{i+} \times n_{+j}}{n}$ are the estimated expected frequencies when H0 is true
  - To determine if H0 is true, compare nij to μij
  - The larger the difference the stronger the evidence against H0
  - Independence corresponds to homogeneity of each outcome probability among the rows
  - Requires cell counts ≥ 5
- Likelihood Ratio Chi-square test 
	- $G2 = 2(Σ n_{ij} \log (\frac{n_{ij}}{μ_{ij}})$
	- Like Pearson $\chi^{2}$, G2 takes its minimum value of 0 when all $n_{ij}$ = $μ_{ij}$ and larger values provide stronger evidence against H0
- Cell Residual
	- $\frac{n_{ij} - μ_{ij}}{\sqrt{μ_{ij}(1-p_{i+})(1-p_{+j})}}$
	- Denominator is the SE of nij – μij under H0
	- A standardized residual that exceeds about 2 or 3 in absolute value indicates a lack of fit of H0 in that cell

### 10. Confounding 
- A **confounder** is a variable associated with both the exposure and outcome that distorts the true relationship. **Controlling for confounding** is necessary to obtain unbiased estimates.
- **Conditional Associations:** Analysis of the association between variables X and Y while controlling for the possible confounder Z
- Example
	- Odds ratios within each age stratum are both 1.0 ≠ 1.95
	- Age is a confounder
- OR1 = OR2 = … = ORk = 1
- Χ2 Test for homogeneity: OR1 ≠ OR2 ≠ OR3
- If conditional estimates are different between strata for the third variable → effect measure modifier
- If effect modification is present report strata-specific estimates




## Key Points:
- **Discrete vs Continuous**: Discrete values are countable; continuous values have many possibilities.
- **Binomial distribution**: Models trials with two outcomes (e.g., success or failure).
- **Poisson distribution**: Used for count data, with mean equal to variance. Poisson approximates the binomial for large samples and rare events. Example: Given event rates, calculates the probability of occurrences, especially for rare events.
- **Multinomial Distribution**: Extends the binomial distribution to more than two possible outcomes.
- **Hypothesis Testing**: Compares observed values with expected ones using a Z or Chi-square test.
- **Relative Risk (RR)**: A ratio of probabilities, especially in cohort studies.
- **Odds Ratio (OR)**: The ratio of odds, commonly used in case-control studies. Approximates relative risk for rare events
- **Chi-square**: Measures the association between categorical variables in contingency tables - Tests independence by comparing observed to expected frequencies.
- **Confidence Intervals (CI)**: Provide a range within which the true parameter is likely to fall. Measure the precision and significance of test results.
- **Confounding**: Occurs when an external variable distorts the observed relationship between two variables.
- **Confounding Control**: Helps isolate the true relationship by adjusting for external variables.
- **Standard Error**: Used to calculate confidence intervals and test statistics.
- **Wald and Likelihood Ratio Tests**: Common methods for statistical inference, used with large samples.