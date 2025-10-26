# Next Experiments Checklist - Pushbutton Ready

**Purpose**: Strengthen methodology framework with strategic experiments that fill critical gaps

**Status**: Updated 2025-10-12 after 1.609 completion

---

## How to Use This Checklist

1. Pick the **first unchecked HIGH PRIORITY** experiment
2. Execute using standard 4-methodology parallel approach
3. Check it off when complete
4. Update findings in this document

**Time per experiment**: 2-4 hours (parallel execution)

---

## 🔴 HIGH PRIORITY - Critical Framework Gaps

These experiments directly strengthen spawn-solutions integration by mapping methodology patterns to common library integration tasks.

### Simulation & Optimization Library Integration ⭐ P0 CRITICAL

**Context**: Zero methodology data for discrete event simulation libraries. Generic building blocks needed for ANY simulation project (scheduling, resource allocation, queuing systems, etc.).

**Design Philosophy**: Create generic "hardware store" components applicable to multiple domains (elevators, manufacturing, call centers, healthcare, etc.)

- [x] **1.700 - Discrete Event Simulation: Basic Queue** (Foundation) ✅ COMPLETE
  - **Task**: Build M/M/1 queue simulation using salabim
  - **Tests**: 4 methodologies × salabim library = 4 implementations
  - **Gap**: No DES library methodology data
  - **Generic Applications**: Customer service queues, manufacturing work-in-progress, call centers, network traffic
  - **Research Value**: Discovers optimal methodology for DES library integration
  - **Result**: Method 3 (Pure TDD) won - 9 minutes, 100% coverage
  - **Expected pattern**: ✅ Confirmed - TDD works excellently for DES
  - **Cross-reference**: Similar pattern expected for 1.620 (NPV Calculator) - deterministic algorithms favor TDD

- [x] **1.701 - Discrete Event Simulation: Animation** (Visualization) ✅ COMPLETE
  - **Task**: Add built-in animation to queue simulation
  - **Tests**: 4 methodologies × animation integration = 4 implementations
  - **Gap**: No visualization methodology for simulation
  - **Generic Applications**: Teaching DES concepts, stakeholder demos, debugging simulation logic, visual presentations
  - **Example Use Cases**: Any queuing system visualization (retail, healthcare, manufacturing, customer service)
  - **Research Value**: Tests methodology effectiveness for visual/graphical code
  - **Result**: Method 3 (Pure TDD) won - 45 minutes, 12 tests passing, 75% coverage
  - **Expected pattern**: ❌ REFUTED - TDD works excellently for visual code using "test structure, not appearance" strategy
  - **Cross-reference**: Pattern may apply to 1.621 (Prophet forecasting visualization)

- [x] **1.702 - Grid Search + Simulation Integration** (Optimization) ✅ COMPLETE
  - **Task**: Parameterized simulation + grid search optimization
  - **Tests**: 4 methodologies × (salabim + grid search + pandas) = 4 implementations
  - **Gap**: No simulation-optimization coupling methodology
  - **Generic Applications**: Parameter tuning for any simulation model, optimization of resource allocation
  - **Example Use Cases**: Finding optimal staffing levels, buffer sizes, scheduling parameters
  - **Research Value**: Complex integration of multiple libraries
  - **Result**: Method 3 won - 98/100, 9m 32s, 257+370 LOC, 24 tests passing
  - **Expected pattern**: ✅ CONFIRMED - Method 3 wins (simulation pattern dominates)
  - **Key Finding**: Closest M3 vs M4 gap ever (2 points) - multi-library helped M4 but not enough

- [x] **1.703 - scipy.optimize + Simulation Integration** (Alternative Optimization) ✅ COMPLETE
  - **Task**: Nelder-Mead optimization with simulation objective function
  - **Tests**: 4 methodologies × scipy.optimize integration = 4 implementations
  - **Gap**: No derivative-free optimization methodology
  - **Generic Applications**: Black-box optimization when gradients unavailable
  - **Example Use Cases**: Alternative to grid search when parameter space is large
  - **Research Value**: Scientific library integration patterns
  - **Result**: Method 3 won - 99/100 🏆 **HISTORIC HIGH**, 6m 48s, 259+477 LOC, 29 tests passing
  - **Expected pattern**: ✅ CONFIRMED - Method 3 wins (simulation pattern dominates)
  - **Key Finding**: ROBUST confidence achieved (N=4)! 99/100 = highest score ever, 6 evaluations (71.4% improvement vs grid search)

**✅ ROBUST CONFIDENCE ACHIEVED (N=4)**:
- Simulation & Optimization pattern **PROVEN**: Method 3 (Pure TDD) optimal
- 4/4 wins for Method 3 (100% success rate)
- Scores: 100% coverage → 75% → 98/100 → **99/100** 🏆
- Pattern holds across: basic simulation, animation, grid search, scipy.optimize
- No more simulation experiments needed - core methodology established!

**Important**: All experiments designed as GENERIC building blocks, not tied to specific applications. Findings are broadly applicable across industries.

---

## 🔴 HIGH PRIORITY - Critical Framework Gaps (Continued)

These experiments directly strengthen spawn-solutions integration by mapping methodology patterns to common library integration tasks.

### Library Wrapper Methodology (PARTIALLY ADDRESSED)

**Context**: spawn-solutions has 16 library discoveries. We now have 2 library wrapper experiments (PROVISIONAL). Need 1-3 more for ROBUST confidence.

- [x] **1.610 - Library Wrapper: Text Processing** ✅ **COMPLETE**
  - **Task**: Generate wrappers for FastText and scikit-learn
  - **Tests**: 4 methodologies × 2 libraries = 8 implementations
  - **Result**: Method 4 (Adaptive TDD) winner - 92-94/100 quality
  - **Key finding**: Simple APIs harder to wrap (need defensive error handling)
  - **Impact**: Established library wrapper methodology (PROVISIONAL)
  - **Status**: Production wrappers copied to spawn-solutions 1.100

- [x] **1.611 - Library Wrapper: Time Series** (Prophet from 1.127) ⭐ SYNERGY ✅ COMPLETE
  - **Task**: Generate Prophet wrapper (from 1.127 research)
  - **Tests**: 4 methodologies
  - **Gap**: Time series common in spawn-solutions
  - **Impact**: HIGH - validates pattern on forecasting libraries
  - **Synergy**: Prophet identified in 1.127 (70% 10-year survival, Meta maintenance mode)
  - **Complexity**: 10-hour learning curve → medium complexity wrapper
  - **Result**: Method 4 won - 96/100 (HIGHEST SCORE EVER!), 2.6 min, 224+249 LOC
  - **Expected pattern**: ✅ CONFIRMED - Method 4 wins (3/3 library wrappers)

- [x] **1.612 - Library Wrapper: ML/Gradient Boosting** (XGBoost) ✅ COMPLETE
  - **Task**: Generate XGBoost wrapper
  - **Tests**: 4 methodologies
  - **Gap**: Complex ML API test
  - **Impact**: HIGH - validates pattern on complex libraries
  - **Result**: Method 4 won - 98/100 (HIGHEST SCORE EVER!), 2.6 min, 225+197 LOC
  - **Expected pattern**: ✅ CONFIRMED - Method 4 perfect code quality (30/30)
  - **Achievement**: ROBUST confidence reached (N=4)

- [x] **1.623 - Library Wrapper: Financial Calculations** (numpy-financial from 1.127) ⭐ SYNERGY ✅ COMPLETE
  - **Task**: Generate numpy-financial wrapper
  - **Tests**: 4 methodologies
  - **Gap**: Simple API test (15 functions: NPV, IRR, PMT, FV, PV)
  - **Impact**: OPTIONAL - validates pattern on simple libraries (already ROBUST)
  - **Synergy**: numpy-financial from 1.127 (95% survival, 2-hour learning, Excel replacement)
  - **Result**: Method 4 won - 96/100, 6.0 min, 717 LOC (optimal)
  - **Expected pattern**: ✅ CONFIRMED - Simple API does NOT change rankings (M4 > M3 > M2 > M1)
  - **Achievement**: VERY STRONG confidence reached (N=5, 100% consistency)

- [ ] **1.624 - Library Wrapper: Quant Finance** (QuantLib from 1.127) ⭐ SYNERGY
  - **Task**: Generate QuantLib wrapper (subset: option pricing only)
  - **Tests**: 4 methodologies
  - **Gap**: Extremely complex library test (100+ hour learning curve)
  - **Impact**: OPTIONAL - tests if extreme complexity affects methodology
  - **Synergy**: QuantLib from 1.127 (95% survival, quant specialist required, 500+ functions)
  - **Expected pattern**: Method 4 should still win (but Method 2 might improve)
  - **Priority**: LOWER (pattern already ROBUST at N=4)

**Status**: 1.610 ✅, 1.611 ✅, 1.612 ✅, 1.623 ✅ complete (N=5, **VERY STRONG** ✅)
**Achievement**: Library wrapper methodology **PROVEN** - Method 4 wins 5/5 with 92-98/100 scores (100% consistency)
**1.127 Synergy**: Prophet validated (1.611), numpy-financial validated (1.623), QuantLib (1.624) available for optional validation

---

### LLM Domain Boundary (Strengthen Finding #09)

**Context**: We know Method 2 works for creative tasks. Need to map creative vs analytical boundary.

- [x] **1.613 - Text Summarization** (Creative LLM CONFIRMED!) ✅ COMPLETE
  - **Task**: Summarize articles/documents using LLM (llama3.2 via ollama)
  - **Tests**: 4 methodologies × 3 styles (concise, detailed, bullet_points)
  - **Gap**: Is summarization creative or analytical?
  - **Impact**: Extends LLM creative pattern beyond poetry
  - **Result**: Method 2 won - 96/100, 8m 9s, 2,641 LOC, 40/40 tests
  - **Expected pattern**: ❌ WRONG PREDICTION - Predicted analytical (Method 4), was creative (Method 2)
  - **Key Finding**: Summarization is CREATIVE (synthesis, judgment, style) not analytical (extraction)
  - **Achievement**: LLM Creative pattern ROBUST (N=4, 100% consistency)
  - **Winning Factors**: Anti-preamble engineering, sophisticated prompts, comprehensive edge cases

- [ ] **1.614 - Code Generation** (Creative or Analytical?)
  - **Task**: Generate code from natural language specs
  - **Tests**: Simple functions vs complex algorithms
  - **Gap**: Where does code generation fall on spectrum?
  - **Impact**: High - critical for spawn-solutions library wrappers
  - **Prompt level**: A vs B
  - **Expected pattern**: Simple=analytical?, complex=creative?

- [ ] **1.615 - Data Extraction** (Analytical LLM) ⭐ HIGHEST PRIORITY
  - **Task**: Extract structured data from unstructured text
  - **Tests**: JSON extraction, entity recognition
  - **Gap**: Test analytical hypothesis (or disprove category entirely)
  - **Impact**: Common spawn-solutions use case
  - **Prompt level**: A vs B
  - **Expected pattern**: Analytical → Method 4 optimal (if analytical pattern exists)
  - **Priority**: CRITICAL - Need to establish if analytical LLM tasks exist

- [ ] **1.616 - Story Generation** (Creative LLM)
  - **Task**: Generate narrative stories from prompts
  - **Tests**: Short stories with character/plot
  - **Gap**: Reinforces creative pattern (N=5)
  - **Impact**: Validates creative domain boundary
  - **Prompt level**: A vs B
  - **Expected pattern**: Creative → Method 2 optimal

**Status**: 1.613 ✅ complete - Text summarization confirmed CREATIVE
**Achievement**: LLM Creative Tasks pattern **ROBUST** (N=4, 100% consistency)
- Poetry tasks: Haiku (95/100), Iambic (88/100), Limerick (92/100)
- Text Summarization: 96/100 ← NEW
- Pattern: Method 2 wins 88-96/100 for synthesis/judgment/style tasks

**Next Priority**: 1.615 (Data Extraction) to test if analytical LLM category exists or if all LLM tasks are creative

---

### CLI Tool Diversity (Strengthen Component Discovery)

**Context**: We have 3 CLI experiments but single domain (JSON validation). Need diverse tool types to validate component discovery patterns.

- [ ] **2.506 - Configuration File Parser** (CLI Tool)
  - **Task**: Parse YAML/JSON/INI config files
  - **Tests**: With/without awareness of existing parsers
  - **Gap**: Does component discovery generalize beyond validators?
  - **Impact**: Common spawn-solutions pattern
  - **Components available**: JSON validator, file path validator
  - **Expected pattern**: 0% discovery without awareness, 100% with hint

- [ ] **2.507 - Log File Analyzer** (CLI Tool)
  - **Task**: Parse and analyze log files
  - **Tests**: With/without awareness of text processing utils
  - **Gap**: Cross-domain component reuse
  - **Impact**: Validates component discovery across domains
  - **Components available**: Validators, text processors
  - **Expected pattern**: Component integration varies by methodology

- [ ] **2.508 - Data Format Converter** (CLI Tool)
  - **Task**: Convert between CSV/JSON/XML formats
  - **Tests**: With/without awareness of existing validators
  - **Gap**: Component composition patterns
  - **Impact**: Common integration task
  - **Components available**: JSON validator, file path validator
  - **Expected pattern**: Strategic component selection emerges

**After these 3 experiments**: Validate component discovery patterns across 6 CLI tools, 3 domains

---

## 🟡 MEDIUM PRIORITY - New Domain Coverage

These experiments open new domains for spawn-solutions methodology recommendations.

### API Integration Patterns

**Context**: spawn-solutions has many API integration experiments (Stripe, payment processors, etc.). Zero methodology data for API wrappers.

- [ ] **1.617 - REST API Client** (API Integration)
  - **Task**: Build wrapper for public REST API (GitHub, Stripe, etc.)
  - **Tests**: 4 methodologies
  - **Gap**: No API integration methodology data
  - **Impact**: CRITICAL - common spawn-solutions Tier 2/3 pattern
  - **Expected pattern**: Simple wrapper → Method 4 (learned from library wrappers)

- [ ] **1.618 - API Error Handling** (API Integration)
  - **Task**: Robust error handling for external APIs
  - **Tests**: Rate limits, retries, circuit breakers
  - **Gap**: Error handling methodology for external services
  - **Impact**: Production-critical pattern
  - **Expected pattern**: Method 4 for strategic error handling

- [ ] **1.619 - API Response Transformation** (API Integration)
  - **Task**: Transform API responses to domain models
  - **Tests**: Parsing, validation, mapping
  - **Gap**: Data transformation methodology
  - **Impact**: Every API integration needs this
  - **Expected pattern**: Method 4 strategic validation

**After these 3 experiments**: API integration methodology established (critical for spawn-solutions service evaluation)

---

### Database Integration

**Context**: Zero database methodology experiments. Needed for spawn-solutions BaaS/PaaS guidance.

- [ ] **1.630 - Database Query Builder** (DB Integration)
  - **Task**: Safe SQL/NoSQL query construction
  - **Tests**: 4 methodologies
  - **Gap**: No database methodology data
  - **Impact**: Common for spawn-solutions BaaS experiments
  - **Expected pattern**: Method 4 (strategic validation for SQL injection)

- [ ] **1.631 - ORM Model Wrapper** (DB Integration)
  - **Task**: Create model layer over database
  - **Tests**: SQLAlchemy, Prisma, or similar
  - **Gap**: ORM abstraction methodology
  - **Impact**: Standard pattern for BaaS integration
  - **Expected pattern**: Method 2 or Method 4 for schema design

**After these 2 experiments**: Database integration guidance for spawn-solutions BaaS experiments

---

### Financial Simulation & Modeling ⭐ NEW DOMAIN (from 1.127 research)

**Context**: Financial simulation spans simple calculations (NPV/IRR) to complex modeling (Monte Carlo, derivatives). Leverages 1.127 library research for real-world use cases.

- [ ] **1.620 - Cash Flow NPV Calculator** (Simple Financial)
  - **Task**: Build NPV/IRR calculator using numpy-financial
  - **Tests**: 4 methodologies
  - **Gap**: No financial calculation methodology data
  - **Libraries**: numpy-financial (from 1.127: 2-hour learning, Excel replacement)
  - **Research Value**: Tests M1-M4 on well-defined financial algorithms
  - **Expected pattern**: Method 3 (Pure TDD) likely wins (deterministic calculations)

- [ ] **1.621 - Revenue Forecasting with Prophet** (Forecasting)
  - **Task**: Build time series forecasting tool for revenue prediction
  - **Tests**: 4 methodologies × Prophet integration
  - **Gap**: No forecasting library methodology
  - **Libraries**: Prophet + pandas (from 1.127: 10-hour learning, Meta-backed)
  - **Research Value**: LLM-adjacent (Prophet params) vs algorithmic (time series)
  - **Expected pattern**: Hybrid task - unclear which method wins

- [ ] **1.622 - Monte Carlo Risk Simulator** (Statistical Modeling)
  - **Task**: Build Monte Carlo simulation for financial risk (10K scenarios)
  - **Tests**: 4 methodologies × scipy.stats integration
  - **Gap**: No statistical simulation methodology
  - **Libraries**: scipy.stats + pandas (from 1.127: 99.9% survival, 50K samples/sec)
  - **Research Value**: Performance-critical + statistical correctness
  - **Expected pattern**: Method 4 (strategic validation) likely wins

**After these 3 experiments**: Financial simulation methodology established, validates spawn-experiments findings apply to finance domain

---

## 🟢 LOWER PRIORITY - Advanced Patterns

These are valuable but not blockers for spawn-solutions integration.

### Hybrid Task Types

- [ ] **1.640 - Code Review Assistant** (Hybrid: Analytical + Creative)
  - **Task**: LLM-based code review with suggestions
  - **Tests**: Does hybrid task benefit from optimized prompts?
  - **Gap**: What about tasks with both analytical and creative components?
  - **Expected pattern**: Unclear - depends on task balance

- [ ] **1.641 - Technical Documentation Generator** (Hybrid)
  - **Task**: Generate docs from code + creative explanations
  - **Gap**: Another hybrid analytical/creative task
  - **Expected pattern**: Unclear - needs investigation

---

### Real-Time / Performance-Critical

- [ ] **1.650 - Streaming Data Processor** (Real-Time)
  - **Task**: Process streaming data with time constraints
  - **Gap**: Performance-critical methodology
  - **Expected pattern**: Method 1 or Method 4 (speed critical)

- [ ] **1.651 - Performance Optimization** (Performance-Critical)
  - **Task**: Optimize existing code for speed
  - **Gap**: Optimization-focused methodology
  - **Expected pattern**: Method 4 adaptive approach

---

## 📊 Progress Tracking

### Current Coverage (After 1.610, 1.611, 1.612, 1.700, 1.701, 1.702, with 1.127 integration)
```
✅ Input Validation: 5 experiments (ROBUST)
✅ Simple Algorithms: 4 experiments (ADEQUATE)
✅ Creative LLM: 3 experiments (PROVISIONAL)
✅ Simulation & Optimization: 3 experiments (STRENGTHENED) ← 1.700, 1.701, 1.702 complete
✅ Library Wrappers: 4 experiments (ROBUST) ← 1.610 FastText/sklearn, 1.611 Prophet, 1.612 XGBoost ✅
⚠️ Analytical LLM: 1 experiment (INSUFFICIENT)
⚠️ CLI Tools: 3 experiments, 1 domain (LIMITED)
🆕 Financial Simulation: 0 experiments (NO DATA) ← NEW DOMAIN from 1.127
❌ API Integration: 0 experiments (NO DATA) ← P0 CRITICAL
❌ Database Integration: 0 experiments (NO DATA)
❌ Web Applications: 0 experiments (NO DATA)
```

### After HIGH PRIORITY Experiments
```
✅ Input Validation: 5 experiments (ROBUST)
✅ Simple Algorithms: 4 experiments (ADEQUATE)
✅ Creative LLM: 4 experiments (ROBUST) ← +1
✅ Simulation & Optimization: 4 experiments (ROBUST) ← +2 (1.702, 1.703)
✅ Library Wrappers: 4 experiments (ROBUST) ← ALREADY COMPLETE ✅
✅ Analytical LLM: 4 experiments (ROBUST) ← +3
✅ CLI Tools: 6 experiments, 3 domains (ROBUST) ← +3
🆕 Financial Simulation: 3 experiments (PROVISIONAL) ← +3 (1.620, 1.621, 1.622)
❌ API Integration: 0 experiments (NO DATA) ← P0 CRITICAL (next priority)
❌ Database Integration: 0 experiments (NO DATA)
```

### After MEDIUM PRIORITY Experiments
```
✅ Input Validation: 5 experiments (ROBUST)
✅ Simple Algorithms: 4 experiments (ADEQUATE)
✅ Creative LLM: 5 experiments (ROBUST)
✅ Simulation & Optimization: 4 experiments (ROBUST)
✅ Library Wrappers: 5 experiments (ROBUST)
✅ Analytical LLM: 4 experiments (ROBUST)
✅ CLI Tools: 6 experiments, 3 domains (ROBUST)
✅ Financial Simulation: 3 experiments (PROVISIONAL)
✅ API Integration: 3 experiments (ADEQUATE) ← +3
✅ Database Integration: 2 experiments (PROVISIONAL) ← +2
```

**Target**: Complete HIGH PRIORITY (19 experiments) = **Robust framework for spawn-solutions integration**

**Progress**: 6/19 complete (1.610 ✅, 1.611 ✅, 1.612 ✅, 1.700 ✅, 1.701 ✅, 1.702 ✅)
**Library Wrappers**: ROBUST confidence achieved (N=4) - Pattern proven ✅
**Simulation & Optimization**: STRENGTHENED confidence (N=3) - Method 3 wins 3/3 ✅
**Next**: 1.703 (scipy.optimize + Simulation) - Reach ROBUST at N=4

---

## 🎯 Execution Strategy

### Quick Wins (4-6 hours each)
1. Pick first unchecked HIGH PRIORITY experiment
2. Use parallel 4-methodology execution (proven process)
3. Include accuracy evaluation from day 1 (lesson from 1.609)
4. Document findings immediately
5. Update this checklist

### Batch Execution (Optional)
- Run multiple LLM experiments in one session (1.610-1.613)
- Run all CLI experiments together (2.506-2.508)
- Maximize learning from related experiments

### Quality Gates
- ✅ All 4 methodologies executed in parallel
- ✅ Timing data collected
- ✅ Code quality evaluation completed
- ✅ Accuracy/output quality measured (if applicable)
- ✅ Findings compared to existing patterns
- ✅ Framework updated with new guidance

---

## 🔄 Maintenance

**When to update this checklist:**
1. After completing each experiment → Check it off
2. When new gaps discovered → Add to appropriate priority
3. When patterns validated → Increase confidence level
4. When spawn-solutions needs guidance → Flag relevant experiments

**Review cadence**: After every 3 experiments completed

---

**Last Updated**: 2025-10-22 (Completed 1.702 Grid Search + Simulation Integration)
**Next Experiment**: **1.703 - scipy.optimize + Simulation Integration** (Reach ROBUST at N=4)
**Progress**: 6/19 HIGH PRIORITY experiments complete (1.610 ✅, 1.611 ✅, 1.612 ✅, 1.700 ✅, 1.701 ✅, 1.702 ✅)
**Major Achievements**:
- Library Wrappers ROBUST ✅ (N=4, Method 4 wins 92-98/100)
- Simulation & Optimization STRENGTHENED ✅ (N=3, Method 3 wins 3/3)
**Maintainer**: spawn-experiments research team

---

## 🔗 Cross-Repository Synergy (spawn-solutions ↔ spawn-experiments)

### 1.127 Financial Simulation Research Integration

**Source**: `/home/ivanadamin/spawn-solutions/research/1.127-financial-simulation`

**What 1.127 provides**:
- 8 Python financial libraries evaluated (pandas, numpy-financial, Prophet, QuantLib, vectorbt, PyMC, statsmodels, scipy.stats)
- Complexity spectrum: 2-hour (numpy-financial) → 100-hour (QuantLib) learning curves
- 10-year survival analysis: 60% (vectorbt) → 99.9% (pandas)
- Real-world use cases: Cash flow modeling, forecasting, Monte Carlo, derivatives pricing
- TCO analysis: $11.4K-$81.7K (3-year) depending on complexity

**How spawn-experiments uses it**:

1. **Library wrapper experiments** (1.611 Prophet ✅, 1.623 numpy-financial, 1.624 QuantLib)
   - Tests M1-M4 methodology on libraries with validated complexity profiles
   - 1.611 Prophet: COMPLETE - Method 4 won 96/100, validates medium-complexity wrappers
   - 1.623-1.624: OPTIONAL - pattern already ROBUST at N=4
   - Research question: Does library complexity affect which methodology produces best code?

2. **Financial simulation domain** (1.620 NPV, 1.621 Forecasting, 1.622 Monte Carlo)
   - Tests M1-M4 on real-world financial use cases
   - Validates findings apply to finance (new domain coverage)
   - Cross-validates 1.127 library recommendations with actual implementation
   - Uses numpy-financial, Prophet, scipy.stats from 1.127 research

3. **Complexity hypothesis testing**
   - Simple API (numpy-financial: 15 functions) vs Complex (QuantLib: 500+ functions)
   - Builds on 1.610 finding: "Simple APIs harder to wrap (need defensive error handling)"
   - Status: Medium complexity validated (Prophet 96/100), simple/extreme complexity optional
   - Expected outcome: Complete library integration guidance across complexity spectrum

**Research questions**:
- Does library learning curve (2-hour vs 100-hour) correlate with optimal methodology?
- Do financial algorithms (deterministic NPV/IRR) favor TDD like DES (1.700 pattern)?
- Does forecasting (Prophet) behave like LLM tasks or algorithmic tasks?

**Expected outcomes**:
- Library wrapper methodology: ✅ ROBUST (N=4) achieved - Prophet validated
- Financial simulation domain: NO DATA → PROVISIONAL (N=3) with 1.620-1.622
- Complexity taxonomy: Medium validated (Prophet), simple/extreme optional (1.623-1.624)

**Strategic value**:
- Bidirectional: spawn-experiments validates 1.127 libraries, 1.127 provides real-world test cases
- Timeless: 1.127 research identifies high-survival libraries (99.9% pandas, 95% QuantLib)
- Practical: Direct application to spawn-solutions library wrapper generation

---

## 🎯 Recommended Next Experiment

Based on current gaps and spawn-solutions needs:

**🚀 RECOMMENDED: 1.703 - scipy.optimize + Simulation Integration**
- P0 CRITICAL gap (Simulation & Optimization N=3, need N=4 for ROBUST)
- **Builds on**: 1.700 (basic queue) + 1.701 (animation) + 1.702 (grid search)
- **Tests**: Advanced optimization library (scipy.optimize) vs simple grid search (1.702)
- Validates Method 3 (Pure TDD) pattern for DES + optimization library coupling
- Tests if complex optimization library changes methodology preference

**Value**: Reach ROBUST confidence (STRENGTHENED → ROBUST)
- spawn-experiments: N=3 → N=4 for ROBUST confidence
- spawn-solutions: Complete optimization methodology (simple + advanced)

**Key Findings from 1.700-1.702**:
- ✅ Method 3 (Pure TDD) wins for DES libraries (3/3 experiments)
- ✅ "Test structure, not appearance" works for visual code (1.701)
- ✅ Simulation pattern dominates library integration pattern (1.702)
- ✅ Closest M3 vs M4 gap ever (2 points) - multi-library helped M4 but not enough
- 📊 Pattern established: Simulation + deterministic algorithms → Method 3 optimal

**Alternative Options**:
- **1.617 - REST API Client** (P0 CRITICAL - switch after simulation ROBUST)
- **1.620-1.622 - Financial Simulation** (1.127 synergy - validates libraries in practice)
- **1.623 - numpy-financial wrapper** (OPTIONAL - library wrappers already ROBUST)
