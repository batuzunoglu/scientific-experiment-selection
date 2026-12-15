# Phase 2 synthetic known-identity calibration benchmark

[Issue #13](https://github.com/batuzunoglu/cears-research-data/issues/13) asks how the order of 12 reference preparations affects known-identity concentration error under the same correction learner and matched budgets. The [earlier sequential replay](CURRENT_STATE.md) found that expected error could fall while individual acquisitions still caused harm. This benchmark tests the acquisition rules across new generated scenarios. The unit of acquisition is one complete reference preparation and the cost is one proxy unit. The coequal identity objective and later RL and SLM comparisons remain charter commitments.

## Frozen generator

Each nominal design has species $s$ and concentration $c$ in ppm. Write $x=(c-10)/10$, $h=(1,x)^T$, and $d=a_s+b_sx+q_sx^2+e$. The frozen-source prediction in the simulation is $p=c-d$. These are generated concentration prediction errors. No spectra are synthesized and no source model is fitted. The 12 candidates follow the public `ACQUISITION` order. The evaluator comprises two independently generated preparations at each of the 18 nominal designs in `SPECIES × LEVELS` order. Candidate and evaluator IDs and noise draws differ. Within a scenario they share the latent target function. The evaluator's uniform nominal grid is prospective design metadata. Its generated outcomes, noise, latent coefficients, regime and metrics stay outside the selector interface.

| Regime | Common intercept SD | Species intercept SD | Slope SD | Quadratic SD | Preparation noise SD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | 0 | 0 | 0 | 0 | 0.5 |
| Intercept | 0 | 2 | 0 | 0 | 0.5 |
| Slope | 0 | 0 | 2 | 0 | 0.5 |
| Matched linear | 0 | 2 | 1 | 0 | 0.5 |
| Common shift | 2 | 0.5 | 0 | 0 | 0.5 |
| Heterogeneous | 0 | 3 | 2 | 0 | 0.5 |
| Nonlinear misspecification | 0 | 2 | 1 | 2 | 0.5 |
| Noisy misspecification | 0 | 2 | 1 | 0 | 1.5 |

Multiply each parameter by an independent standard normal, with the common draw shared over species. The values are original illustrative choices in ppm. The working model neither pools species in the common-shift regime nor changes its fixed slope/intercept prior or likelihood noise elsewhere.

Use NumPy PCG64 and SeedSequence entropy `[20261214, seed, role]`. Role 0 draws the common normal, six intercept normals, six slope normals and six quadratic normals. Role 1 draws candidate normals in legacy acquisition order. Role 2 draws evaluator normals in species, level, preparation order. Pair these primitives across regimes within seed. Benchmark scenario seeds 5001–5020 are reserved until the freeze. Role 3 starts a fresh stream per policy with entropy `[20261214, seed, 3, tie_seed]` for tie/order seeds 7, 11 and 19. For uniform choices and score ties, draw a uniform index in the eligible candidates sorted by complete candidate ID. Score ties have absolute tolerance $10^{-12}$ in the score's units.

## Shared learner and acquisition rules

The working prior is $N(0,\operatorname{diag}(4,1))$ over intercept and slope independently per species. The likelihood noise variance is $r=0.25\,\mathrm{ppm}^2$. An acquired design reveals one residual $d$. Let $v=\Sigma h$ and $D=r+h^Tv$. Then $m'=m+v(d-h^Tm)/D$ and $\Sigma'=\Sigma-vv^T/D$. The adjusted estimate is $p+h^Tm_s$, with no clipping. The fixed zero mean recovers the frozen source at budget zero. This is a new common learner for all arms. The old replay used acquired residual averages.

- Uniform chooses among all remaining references.
- Balanced chooses among remaining references of the least sampled species.
- Higher-level coverage restricts balanced eligibility to the higher remaining level per eligible species.
- Residual priority matches balanced coverage for the first six choices. It then favors the singly sampled species with largest absolute first residual.
- Uncertainty sampling maximizes $h_a^T\Sigma_s h_a$.
- Goal-oriented Bayesian design maximizes $G(a)=\frac1{18}\sum_{t:s_t=s_a}(h_t^T\Sigma_s h_a)^2/(r+h_a^T\Sigma_s h_a)$. This follows by inserting the rank-one covariance update into $\frac1{18}\sum_t h_t^T(\Sigma_t-\Sigma'_t)h_t$. The criterion minimizes expected integrated squared prediction error under the working linear-Gaussian model by reducing the integrated latent posterior variance. It is a prediction-space A-optimal (I-optimal-style) criterion. The preparation noise adds a constant and cancels from the reduction.

The two variance rules depend only on acquisition geometry. They can be planned in advance for a fixed tie stream even though the posterior means learn from the acquired responses. Their rankings can differ, as they do at the fabricated prior check. With constant Gaussian likelihood noise, information gain about the parameter for a scalar observation would be $\tfrac12\log(1+h_a^T\Sigma_sh_a/r)$, monotone in the uncertainty score. The goal-oriented score instead uses cross-covariance with the target designs. Neither policy searches for a maximizing input of an unknown objective function. Residual priority uses response values and can change its future choices after a reveal.

## Evaluation

For signed error $E=p+h^Tm_s-c$, report mean $|E|$, $\sqrt{\operatorname{mean}(E^2)}$ and mean $E$, weighted equally over the 36 preparations. Score every budget 0–12 after completing acquisition independently of evaluation. At budget zero and 12 the policy predictions within each scenario must agree within $10^{-12}$ ppm. The primary comparison is mean MAE over budgets 1–11. Secondary windows are 1–6 and 7–11 plus the two endpoints. At each budget report mean interval width, latent and predictive variances, empirical predictive coverage, and acquisition ordering, eligibility, ties, species coverage and failures. Deterioration is the fraction of trajectories with MAE or RMSE more than $10^{-12}$ ppm above budget zero or the previous checkpoint. Previous-step deterioration has no value at budget zero.

For 95% intervals let $w=\Phi^{-1}(0.975)\sqrt{h^T\Sigma_sh+r}$. An evaluator is covered when $|E|\leq w$. Working model expected coverage is 0.95 by construction. For a distinct simulator-only diagnostic, conditional on the actual generated $(a_s,b_s,q_s)$ and the acquired correction, let $\delta=h^Tm_s-(a_s+b_sx+q_sx^2)$ and $\sigma_e$ be true simulated preparation noise SD. Expected coverage for a fresh preparation of this design is $\Phi((\delta+w)/\sigma_e)-\Phi((\delta-w)/\sigma_e)$. Average this probability uniformly over the grid. Empirical coverage instead uses the two fixed independent preparation draws per design. The simulator-only calculation feeds neither selection nor the learner.

Within a regime and seed, average the three orderings per policy before subtracting comparator scores. The paired designs compare each variance rule with Uniform and Balanced, and Bayesian design directly with Uncertainty. The Residual priority minus Balanced comparison retains a connection to Issue #11. For the pooled comparison, average the eight regime differences within each seed before computing across-seed means, sample SD and MCSE (SD divided by the square root of valid seed count). The 20 seeds are replication units. A failed constituent leaves the related comparison undefined and its planned denominator remains visible. Do not use the score matrix for tuning or interpret Monte Carlo SE as uncertainty about physical systems.

## Sources and reproducibility

Cohn, Ghahramani and Jordan (1996), *Active Learning with Statistical Models*, JAIR 4, 129–145, supplies the distinction between selecting for learner variance and integrating variance over an input distribution. Attia, Alexanderian and Saibaba (2018), *Goal-oriented optimal design of experiments for large-scale Bayesian linear inverse problems*, Inverse Problems 34(9), 095009, motivates prediction-space posterior covariance as a design criterion. Neuberger, Alexanderian and van Bloemen Waanders (2025), *Goal Oriented Optimal Design of Infinite-Dimensional Bayesian Inverse Problems using Quadratic Approximations*, J Sci Comput 105, 55, supplies analogous goal-oriented variance framing for nonlinear goal functionals. The finite-grid formula above is derived directly from this project's working model. The preceding sources provide methodological context. The nominal design, stress regimes, settings and magnitudes come from the project and Issue #13. [Cohn et al.](https://doi.org/10.1613/jair.295) · [Attia et al.](https://doi.org/10.1088/1361-6420/aad210) · [Neuberger et al.](https://link.springer.com/article/10.1007/s10915-025-03073-y)

The locked evaluation concerns new generated preparations at known nominal designs within a shared simulated batch. It gives no direct estimate of physical assay accuracy, performance across real batches, joint identification and concentration, or measured acquisition cost. Synthetic results supply method comparisons for subsequent review, with later prospective experiments, rewards and policy training requiring separate decisions.

See the [experiment record](EXPERIMENT_TEMPLATE.md) for the exact commands, artifacts and status.
