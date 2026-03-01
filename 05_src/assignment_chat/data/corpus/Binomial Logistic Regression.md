Binary Logistic Regression is used to model the relationship between a **binary outcome** (e.g., success/failure, disease/no disease) and one or more predictor variables (which can be continuous or categorical).
### Binomial Distribution and Logistic Regression
In binary logistic regression, the **binomial distribution** is used to model the outcome, where the probability \( $\pi$\) represents the event occurring, and \( n \) represents the number of trials:
$P(y) = \binom{n}{y} \pi^y (1 - \pi)^{n-y}$
Where:
- \( y \) = 0, 1, 2,…, n (number of successes),
- \( $\pi$ \) is the probability of success.
The mean is \( $n\pi$ \) and the variance is \( $n\pi(1 - \pi)$ \).
$\binom{n}{x} = \frac{n!}{x! \times (n-x)!}$

### Statistical Inference
- MLE is used to quantify the effect of a predictor in terms of a log-odds ratio
- this logistic regression model produces nearly identical results to the 2x2 table
#### Wald Estimates
- good for large models where we assume beta coeffs take on a normal distribution 
- Beta confidence Interval: $\beta \pm z_{\frac{\alpha}{2}}(SE)$
- OR confidence interval: $\exp{\left( \beta \pm z_{\frac{\alpha}{2}}(SE) \right)}$
- Test statistic: $z=\frac{\beta}{SE}$
- Significance Test: $Z^{2} \approx \chi^{2}$
	- check that the resulting $\chi^{2}$ is greater than the critical value for alpha = 0.05 
#### Likelihood Ratio Inference
- more robust method - good for small samples or where probabilities are closer to 0 or 1
- Beta and OR confidence intervals: provided by software
- $\chi^{2}_{1}$ = difference in -2LL model with and without the predictor of interest

### Model Testing and Fitting
#### Likelihood Ratio Model Testing
- Saturated model: has separate parameters for each observation (baseline model fit)
- Deviance: Difference in -2LL with saturated model
	- simpler models have larger deviance
- To test b/w nested models, you test difference between -2LL
#### Goodness of Fit
- assess fit of model in terms of parameters, functional form and underlyding distribution
- based upon the observed and predicted values - a good model is where the predicted and observed values are close, and any departures are random
#### Pearson Chi-Sq GOF
- degrees of freedom = number of rows (# of groups) in the table minus the number of parameters
- $\chi^2 = \sum \frac{(O - E)^2}{E}$
	- Where \( O \) is observed, and \( E \) is the expected frequency under the null hypothesis.
	- With sample size n and cell counts $n_{ij}$, the values $μ_{ij}$ = $\frac{n_{i+} \times n_{+j}}{n}$ are the estimated expected frequencies when H0 is true
	- To determine if H0 is true, compare nij to μij
- deviance calculated by comparing -2LL between saturated model and fitted model
- Pearson residuals based on observed - predicted values in pearson calculation
	- Rule of Thumb, residuals > 2 indicates lack of fit
##### Hypothesis Testing Pearson GOF
- $H_{0}$: observed = predicted
	- failing to reject null means that there is no evidence that observed and predicted values diff (at specified significance level)
- ! For GOF tests, we use $\alpha$ = 0.10
#### Hosmer-Lemeshow GOF 
- useful for testing functional form, predictive power, and GOF
- divides subjects into deciles based on predicted probs, computes chi squared from observed and expected frequencies
$HL = \sum_{j=1}^{G}\frac{(o_{j}-n_{j}\bar{\pi}_{j})^2}{n_{j}\bar{\pi}_{j}(1-\bar{\pi}_{j})}$
##### Hypothesis testing Hosmer-Lemeshow GOF
   - This test assesses how well the model fits the data. 
   - Null hypothesis is that the model fits well
   - A large p-value (>0.05) indicates that the model fits well (we **fail to reject** the null hypothesis)
   - small p-value (<0.05) suggests poor fit.
#### Other Model Fit Statistics
Test the explanatory capacity if your model through:
- -2LogL: Differences between intercept only versus intercept plus covariates
- Score : based on the change in logL over the change in betas
- AIC: Akaike’s information criterion – trade-off between bias and variance
- NB: These are similar to overall F tests in linear regression - i.e., is your model explaining anything?
- Overdispersion factor: calculated by the ratio of the GOF statistic/df
	- Rule of Thumb, if ODF > 1.5, we worry about it
	- Overdispersion does not affect the parameter estimates - only the variance estimates – which go on to affect your p-values and confidence intervals

