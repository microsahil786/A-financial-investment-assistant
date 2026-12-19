# User Story to Function & Test Mapping (US-01 to US-40)

Four sprints across four team members (10 user stories per member: 3 in Sprint 1, 3 in Sprint 2, 3 in Sprint 3, 1 in Sprint 4).

| ID | Sprint | Owner | Function Full Path | Summary |
|---|---|---|---|---|
| US-01 | Sprint 1 | `tbs4` | `investment_assistant.profile_manager.create_investor_profile` | Validate investor registration & classify tier |
| US-02 | Sprint 1 | `tbs4` | `investment_assistant.profile_manager.assess_risk_tolerance` | Multi-factor risk score (0–100) & category |
| US-03 | Sprint 1 | `tbs4` | `investment_assistant.profile_manager.calculate_emergency_fund_target` | Recommended reserve months, shortfall & status |
| US-04 | Sprint 2 | `tbs4` | `investment_assistant.profile_manager.evaluate_investment_goal` | Inflation-adjusted goal projection & feasibility |
| US-05 | Sprint 2 | `tbs4` | `investment_assistant.profile_manager.recommend_asset_allocation` | Normalized asset-class target weights |
| US-06 | Sprint 2 | `tbs4` | `investment_assistant.profile_manager.calculate_debt_to_income_readiness` | Debt vs. investing priority recommendation |
| US-07 | Sprint 3 | `tbs4` | `investment_assistant.profile_manager.compute_savings_capacity` | Net surplus & monthly investable capacity |
| US-08 | Sprint 3 | `tbs4` | `investment_assistant.profile_manager.adjust_profile_for_life_event` | Adjust profile & risk on major life events |
| US-09 | Sprint 3 | `tbs4` | `investment_assistant.profile_manager.validate_kyc_suitability` | Regulatory suitability & capacity-for-loss check |
| US-10 | Sprint 4 | `tbs4` | `investment_assistant.profile_manager.generate_investor_summary` | Holistic financial health score & actions |
| US-11 | Sprint 1 | `shs16` | `investment_assistant.portfolio_manager.create_portfolio` | Initialize portfolio, currency & target weights |
| US-12 | Sprint 1 | `shs16` | `investment_assistant.portfolio_manager.execute_buy_order` | Buy order with cash, fees & average cost update |
| US-13 | Sprint 1 | `shs16` | `investment_assistant.portfolio_manager.execute_sell_order` | Sell order with holding check & realized P&L |
| US-14 | Sprint 2 | `shs16` | `investment_assistant.portfolio_manager.calculate_portfolio_valuation` | Total value, unrealized P&L & class weights |
| US-15 | Sprint 2 | `shs16` | `investment_assistant.portfolio_manager.check_rebalancing_needed` | Absolute & relative drift threshold detection |
| US-16 | Sprint 2 | `shs16` | `investment_assistant.portfolio_manager.generate_rebalance_plan` | Ordered SELL/BUY rebalance trade plan |
| US-17 | Sprint 3 | `shs16` | `investment_assistant.portfolio_manager.process_dividend_payout` | Cash or DRIP dividend with withholding tax |
| US-18 | Sprint 3 | `shs16` | `investment_assistant.portfolio_manager.apply_corporate_action` | Stock split, reverse split & ticker merger |
| US-19 | Sprint 3 | `shs16` | `investment_assistant.portfolio_manager.evaluate_concentration_risk` | Single-asset, sector & currency concentration |
| US-20 | Sprint 4 | `shs16` | `investment_assistant.portfolio_manager.simulate_dca_schedule` | Dollar-Cost Averaging growth & fee drag |
| US-21 | Sprint 1 | `sm1413` | `investment_assistant.analytics_engine.calculate_periodic_returns` | Simple & log return series + cumulative return |
| US-22 | Sprint 1 | `sm1413` | `investment_assistant.analytics_engine.calculate_cagr_and_twr` | CAGR & compounded Time-Weighted Return |
| US-23 | Sprint 1 | `sm1413` | `investment_assistant.analytics_engine.calculate_volatility_and_var` | Annualized volatility & Parametric/Historical VaR |
| US-24 | Sprint 2 | `sm1413` | `investment_assistant.analytics_engine.calculate_sharpe_and_sortino` | Sharpe & Sortino risk-adjusted performance |
| US-25 | Sprint 2 | `sm1413` | `investment_assistant.analytics_engine.calculate_max_drawdown` | Peak-to-trough drawdown & recovery flag |
| US-26 | Sprint 2 | `sm1413` | `investment_assistant.analytics_engine.compute_beta_and_alpha` | Portfolio Beta & annualized Jensen's Alpha |
| US-27 | Sprint 3 | `sm1413` | `investment_assistant.analytics_engine.score_asset_fundamentals` | Multi-factor fundamental valuation score |
| US-28 | Sprint 3 | `sm1413` | `investment_assistant.analytics_engine.run_stress_test_scenario` | Macroeconomic shock stress-test simulation |
| US-29 | Sprint 3 | `sm1413` | `investment_assistant.analytics_engine.calculate_correlation_diversification` | Pairwise Pearson correlation matrix & quality |
| US-30 | Sprint 4 | `sm1413` | `investment_assistant.analytics_engine.rank_investment_opportunities` | Risk-filtered composite opportunity ranking |
| US-31 | Sprint 1 | `krk13` | `investment_assistant.tax_and_advisory.calculate_capital_gains_tax` | CGT calculation with exemptions & loss offset |
| US-32 | Sprint 1 | `krk13` | `investment_assistant.tax_and_advisory.identify_tax_loss_harvesting` | Net-beneficial TLH scanner & wash-sale flag |
| US-33 | Sprint 2 | `krk13` | `investment_assistant.tax_and_advisory.optimize_account_wrapper_allocation` | Pension/ISA/Taxable wrapper tax-drag optimizer |
| US-34 | Sprint 2 | `krk13` | `investment_assistant.tax_and_advisory.evaluate_fee_impact` | Compounded TER & platform fee erosion |
| US-35 | Sprint 2 | `krk13` | `investment_assistant.tax_and_advisory.generate_market_alerts` | Stop-loss, take-profit & drift alerts |
| US-36 | Sprint 3 | `krk13` | `investment_assistant.tax_and_advisory.recommend_retirement_withdrawal` | Dynamic guardrail safe withdrawal engine |
| US-37 | Sprint 1 | `krk13` | `investment_assistant.storage.save_application_state` | Atomic JSON state serialization with backup |
| US-38 | Sprint 3 | `krk13` | `investment_assistant.storage.load_application_state` | Schema-validated JSON state deserialization |
| US-39 | Sprint 3 | `krk13` | `investment_assistant.cli.export_investment_report_text` | Plain-text comprehensive advisory report |
| US-40 | Sprint 4 | `krk13` | `investment_assistant.cli.process_cli_command` | Text-based CLI command dispatcher & menu |
