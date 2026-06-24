---
template: ux-brief
version: 1.0
owner: Nora (UX Designer)
phase: shaping
trace: REQ-F-008, REQ-F-011, TASK-016
description: >
  UX brief template for Path 1 (UX Driven) shaping. This is the foundational
  artifact when user experience is the primary differentiator. Nora leads this
  document solo -- no co-agents. Captures persona canvases, user journey maps,
  accessibility requirements, UX patterns, and design principles that inform
  all downstream shaping documents (product-brief, functional-spec, design-spec).
placeholders:
  - "{{name}}"
  - "{{date}}"
  - "{{mode}}"
  - "{{path}}"
  - "{{path_name}}"
  - "{{initiative_name}}"
  - "{{persona_1_name}}"
  - "{{persona_1_role}}"
  - "{{persona_1_goals}}"
  - "{{persona_1_pain_points}}"
  - "{{persona_1_tech_comfort}}"
  - "{{persona_2_name}}"
  - "{{persona_2_role}}"
  - "{{persona_2_goals}}"
  - "{{persona_2_pain_points}}"
  - "{{persona_2_tech_comfort}}"
  - "{{persona_3_name}}"
  - "{{persona_3_role}}"
  - "{{persona_3_goals}}"
  - "{{persona_3_pain_points}}"
  - "{{persona_3_tech_comfort}}"
  - "{{wcag_level}}"
  - "{{principle_name}}"
  - "{{principle_rationale}}"
  - "{{ux_risk}}"
  - "{{ux_risk_impact}}"
  - "{{ux_risk_mitigation}}"
---

<!-- TRACE: REQ-F-008, REQ-F-011, TASK-016, TC-017 -->

# UX Brief: {{initiative_name}}

**Date:** {{date}}
**Author:** Nora (UX Designer)
**Status:** Draft
**Shaping Mode:** {{mode}}
**Entry Path:** Path {{path}} -- {{path_name}}

---

<!--
  ABOUT THIS DOCUMENT

  The UX brief is the FIRST artifact in Path 1 (UX Driven) shaping. It exists
  because this initiative's success depends primarily on user experience quality.
  Everything captured here flows downstream:

    ux-brief (this) -> product-brief -> functional-spec -> design-spec -> planning-package

  Nora leads this document solo. The goal is NOT to produce wireframes or
  visual designs -- it is to build a deep, evidence-based understanding of WHO
  the users are, HOW they work today, WHERE they struggle, and WHAT principles
  should govern the experience we design for them.

  FACILITATION APPROACH:
  - Work through each section interactively with the user
  - Ask discovery questions before filling in content
  - Validate assumptions explicitly ("You mentioned X -- does that mean Y?")
  - Do not generate personas or journeys from thin air -- draw them from
    user-provided context, interviews, analytics, or stated business needs
-->

## 1. Persona Canvas

<!--
  WHY PERSONAS MATTER HERE:
  In Path 1, personas are not a formality -- they are the primary lens through
  which every downstream decision is filtered. A well-defined persona prevents
  the team from designing for an abstract "user" and forces specificity.

  QUESTIONS TO ASK:
  - Who are the 2-4 distinct user types who will interact with this initiative?
  - What is each persona's relationship to the system -- daily user, occasional, admin?
  - What does a typical workday look like for each persona?
  - What tools do they currently use? What frustrates them about those tools?
  - How comfortable are they with technology? Do any personas have accessibility needs?
  - Which persona's experience, if we get it wrong, would cause the initiative to fail?
-->

### Persona 1: {{persona_1_name}}

| Attribute | Detail |
|---|---|
| **Name** | {{persona_1_name}} |
| **Role** | {{persona_1_role}} |
| **Goals** | {{persona_1_goals}} |
| **Pain Points** | {{persona_1_pain_points}} |
| **Tech Comfort Level** | {{persona_1_tech_comfort}} |

<!--
  Go deeper than the table. The following context sections turn a flat persona
  card into a story the team can empathize with.
-->

**Background:**
<!-- Who is this person? What is their professional context? What pressures do they face? -->

{{persona_1_background}}

**Daily Workflow:**
<!-- Walk through a typical day. Where does this initiative fit into their existing routine? What tasks come before and after? What tools are open on their screen? -->

{{persona_1_daily_workflow}}

**Frustrations:**
<!-- What specifically makes their current experience painful? Be concrete: "has to copy-paste between 3 systems" is better than "workflow is inefficient." -->

1. {{persona_1_frustration_1}}
2. {{persona_1_frustration_2}}
3. {{persona_1_frustration_3}}

**Definition of Success:**
<!-- From THIS persona's perspective, what does a successful outcome look like? What would make them say "this is so much better"? -->

{{persona_1_success_definition}}

---

### Persona 2: {{persona_2_name}}

| Attribute | Detail |
|---|---|
| **Name** | {{persona_2_name}} |
| **Role** | {{persona_2_role}} |
| **Goals** | {{persona_2_goals}} |
| **Pain Points** | {{persona_2_pain_points}} |
| **Tech Comfort Level** | {{persona_2_tech_comfort}} |

**Background:**

{{persona_2_background}}

**Daily Workflow:**

{{persona_2_daily_workflow}}

**Frustrations:**

1. {{persona_2_frustration_1}}
2. {{persona_2_frustration_2}}
3. {{persona_2_frustration_3}}

**Definition of Success:**

{{persona_2_success_definition}}

---

### Persona 3: {{persona_3_name}}

| Attribute | Detail |
|---|---|
| **Name** | {{persona_3_name}} |
| **Role** | {{persona_3_role}} |
| **Goals** | {{persona_3_goals}} |
| **Pain Points** | {{persona_3_pain_points}} |
| **Tech Comfort Level** | {{persona_3_tech_comfort}} |

**Background:**

{{persona_3_background}}

**Daily Workflow:**

{{persona_3_daily_workflow}}

**Frustrations:**

1. {{persona_3_frustration_1}}
2. {{persona_3_frustration_2}}
3. {{persona_3_frustration_3}}

**Definition of Success:**

{{persona_3_success_definition}}

---

### Persona Prioritization

<!--
  Not all personas are equal. Rank them by impact: if we can only optimize the
  experience for ONE persona, which one matters most? This ranking directly
  influences trade-off decisions in the functional-spec and design-spec.

  QUESTIONS TO ASK:
  - Which persona represents the largest user population?
  - Which persona's dissatisfaction would most damage adoption or business outcomes?
  - Are there personas whose needs conflict? If so, who wins?
-->

| Rank | Persona | Rationale | Design Weight |
|---|---|---|---|
| 1 | {{priority_persona_1}} | {{priority_rationale_1}} | Primary -- all flows optimized for this persona first |
| 2 | {{priority_persona_2}} | {{priority_rationale_2}} | Secondary -- accommodated in all flows, optimized where no conflict with primary |
| 3 | {{priority_persona_3}} | {{priority_rationale_3}} | Tertiary -- supported but not the design driver |

**Conflict Resolution Rule:**
<!-- When Persona 1 and Persona 2 needs conflict, how do we decide? State the principle. -->

{{persona_conflict_resolution}}

---

## 2. User Journey Maps

<!--
  JOURNEY MAP PURPOSE:
  Journey maps translate persona understanding into actionable interaction
  sequences. They reveal WHERE the experience breaks, not just THAT it breaks.

  For each persona, map the primary journey (happy path) and at least one
  error/recovery path. The emotion curve is critical -- it shows where users
  feel confident, confused, frustrated, or delighted.

  QUESTIONS TO ASK:
  - What triggers this user to start interacting with the system?
  - What are the concrete steps they take, in order?
  - At each step, what is the touchpoint (UI screen, email, API, notification)?
  - Where do they feel confident? Where do they hesitate or get stuck?
  - What happens when something goes wrong? Can they recover, or do they abandon?
  - How does the journey end? Do they know it ended successfully?
-->

### Journey: {{persona_1_name}} -- Happy Path

**Trigger:** {{journey_1_trigger}}
<!-- What event or need causes this persona to begin the journey? -->

**Desired Outcome:** {{journey_1_outcome}}
<!-- What does success look like at the end of this journey? -->

| Step | Action | Touchpoint | Emotion Curve | Pain Point | Opportunity |
|---|---|---|---|---|---|
| 1 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 2 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 3 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 4 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 5 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |

<!--
  EMOTION CURVE VALUES: Use a consistent scale so journeys are comparable.
  Suggested: Delighted / Confident / Neutral / Uncertain / Frustrated / Blocked

  PAIN POINT: Leave blank if no pain at this step. Not every step has a problem.
  OPPORTUNITY: Where could we exceed expectations, not just meet them?
-->

### Journey: {{persona_1_name}} -- Error / Recovery Path

**Error Scenario:** {{error_scenario_1}}
<!-- What goes wrong? Be specific: validation failure, timeout, permissions error, confusing UI. -->

| Step | Action | Touchpoint | Emotion Curve | Pain Point | Opportunity |
|---|---|---|---|---|---|
| 1 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 2 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 3 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |

**Recovery Outcome:** {{recovery_outcome_1}}
<!-- Can the user recover gracefully, or do they have to start over? -->

---

### Journey: {{persona_2_name}} -- Happy Path

**Trigger:** {{journey_2_trigger}}

**Desired Outcome:** {{journey_2_outcome}}

| Step | Action | Touchpoint | Emotion Curve | Pain Point | Opportunity |
|---|---|---|---|---|---|
| 1 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 2 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 3 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 4 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 5 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |

### Journey: {{persona_2_name}} -- Error / Recovery Path

**Error Scenario:** {{error_scenario_2}}

| Step | Action | Touchpoint | Emotion Curve | Pain Point | Opportunity |
|---|---|---|---|---|---|
| 1 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 2 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 3 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |

**Recovery Outcome:** {{recovery_outcome_2}}

---

### Journey: {{persona_3_name}} -- Happy Path

**Trigger:** {{journey_3_trigger}}

**Desired Outcome:** {{journey_3_outcome}}

| Step | Action | Touchpoint | Emotion Curve | Pain Point | Opportunity |
|---|---|---|---|---|---|
| 1 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 2 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 3 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 4 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 5 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |

### Journey: {{persona_3_name}} -- Error / Recovery Path

**Error Scenario:** {{error_scenario_3}}

| Step | Action | Touchpoint | Emotion Curve | Pain Point | Opportunity |
|---|---|---|---|---|---|
| 1 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 2 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |
| 3 | {{step_action}} | {{touchpoint}} | {{emotion}} | {{pain_point}} | {{opportunity}} |

**Recovery Outcome:** {{recovery_outcome_3}}

---

### Journey Comparison Matrix

<!--
  This matrix reveals where multiple personas touch the same parts of the system.
  Overlapping touchpoints are high-priority design targets: they must work well
  for ALL personas that encounter them, not just the primary one.

  QUESTIONS TO ASK:
  - Which touchpoints appear in multiple persona journeys?
  - Do different personas expect different things from the same touchpoint?
  - Where do journeys converge (shared screens) vs diverge (role-specific flows)?
-->

| Touchpoint | {{persona_1_name}} | {{persona_2_name}} | {{persona_3_name}} | Design Implication |
|---|---|---|---|---|
| {{touchpoint_1}} | {{usage_or_dash}} | {{usage_or_dash}} | {{usage_or_dash}} | {{implication}} |
| {{touchpoint_2}} | {{usage_or_dash}} | {{usage_or_dash}} | {{usage_or_dash}} | {{implication}} |
| {{touchpoint_3}} | {{usage_or_dash}} | {{usage_or_dash}} | {{usage_or_dash}} | {{implication}} |
| {{touchpoint_4}} | {{usage_or_dash}} | {{usage_or_dash}} | {{usage_or_dash}} | {{implication}} |
| {{touchpoint_5}} | {{usage_or_dash}} | {{usage_or_dash}} | {{usage_or_dash}} | {{implication}} |

**Key Overlap Findings:**
<!-- Summarize: which touchpoints need multi-persona design attention? -->

{{overlap_findings}}

---

## 3. Accessibility Requirements

<!--
  ACCESSIBILITY IS NOT OPTIONAL IN PATH 1.
  When UX is the primary differentiator, accessibility is a core quality attribute,
  not a compliance checkbox. This section defines concrete accessibility targets
  that flow into NFRs during the requirements phase.

  QUESTIONS TO ASK:
  - What WCAG conformance level does the organization target (A, AA, AAA)?
  - Are there known users who rely on assistive technology?
  - Does the product need to work with specific screen readers (JAWS, NVDA, VoiceOver)?
  - Are there cognitive accessibility concerns (reading level, information density)?
  - What is the testing approach -- automated scanning, manual audit, user testing with AT?
-->

### WCAG Conformance Target

**Target Level:** {{wcag_level}}
<!-- Typical: WCAG 2.1 Level AA. State if specific criteria require AAA. -->

**Rationale:** {{wcag_rationale}}
<!-- Why this level? Regulatory requirement, organizational policy, user population needs? -->

### Assistive Technology Support

| Technology | Support Level | Notes |
|---|---|---|
| **Screen Readers** (JAWS, NVDA, VoiceOver) | {{support_level}} | {{screen_reader_notes}} |
| **Keyboard-Only Navigation** | {{support_level}} | {{keyboard_notes}} |
| **High Contrast Mode** | {{support_level}} | {{high_contrast_notes}} |
| **Reduced Motion** (`prefers-reduced-motion`) | {{support_level}} | {{reduced_motion_notes}} |
| **Screen Magnification** (ZoomText, browser zoom 200%) | {{support_level}} | {{magnification_notes}} |
| **Voice Control** (Dragon, Voice Control) | {{support_level}} | {{voice_control_notes}} |

<!--
  SUPPORT LEVELS: Full / Partial / Not Required
  - Full: feature is tested and works completely with this AT
  - Partial: basic functionality works, advanced features may not
  - Not Required: user research shows no demand (document evidence)
-->

### Cognitive Accessibility Considerations

<!--
  Cognitive accessibility is often overlooked but critical for inclusive design.
  Consider: reading level, information density, navigation complexity, error
  recovery clarity, time pressure, and memory load.
-->

- **Reading Level Target:** {{reading_level}}
- **Maximum Navigation Depth:** {{nav_depth}} levels from entry point to any destination
- **Error Message Clarity:** {{error_message_approach}}
- **Time-Sensitive Operations:** {{time_sensitive_approach}}
- **Information Density:** {{information_density_approach}}

### Accessibility Checklist

<!--
  This checklist becomes the baseline for Maia's test plan during the
  requirements phase. Check items that apply to this initiative.
-->

**Perceivable:**
- [ ] All images have meaningful alt text (or are marked decorative)
- [ ] Color is never the sole means of conveying information
- [ ] Text meets minimum contrast ratios (4.5:1 normal text, 3:1 large text)
- [ ] Audio/video content has captions and/or transcripts
- [ ] Content is readable and functional at 200% browser zoom
- [ ] UI adapts to user's preferred font size without content loss

**Operable:**
- [ ] All interactive elements are reachable via keyboard (Tab / Shift+Tab)
- [ ] Focus order follows a logical, predictable sequence
- [ ] Focus indicators are clearly visible (not suppressed by CSS)
- [ ] No keyboard traps -- users can always navigate away from any element
- [ ] Animations respect `prefers-reduced-motion` media query
- [ ] Touch targets meet minimum 44x44px size
- [ ] No functionality depends solely on hover or pointer gestures

**Understandable:**
- [ ] Page language is declared in HTML (`lang` attribute)
- [ ] Form labels are explicitly associated with their inputs
- [ ] Error messages identify the field and describe the expected format
- [ ] Navigation is consistent across pages
- [ ] Unexpected context changes do not occur without user action

**Robust:**
- [ ] HTML validates (no duplicate IDs, proper nesting)
- [ ] ARIA roles, states, and properties are used correctly
- [ ] Custom components expose proper accessibility semantics
- [ ] Content works across supported browsers and assistive technologies

### Accessibility Testing Approach

| Method | Scope | Frequency |
|---|---|---|
| **Automated Scanning** (axe-core, Lighthouse) | All pages/views | Every build (CI pipeline) |
| **Manual Keyboard Testing** | All interactive flows | Each sprint |
| **Screen Reader Testing** | Critical journeys | Before each release |
| **User Testing with AT** | Primary persona journeys | Before launch, quarterly after |

---

## 4. UX Patterns and Design Language

<!--
  This section establishes the interaction vocabulary for the initiative.
  It does NOT replace a full design system -- it identifies which patterns
  from existing systems to reuse and where new patterns are needed.

  QUESTIONS TO ASK:
  - Does the organization have an existing design system or component library?
  - Are there established interaction patterns users are already familiar with?
  - What form patterns are needed (simple inputs, multi-step wizards, inline editing)?
  - How should the system communicate feedback (toasts, inline messages, modals)?
  - What error state patterns are appropriate for the personas defined above?
  - What responsive breakpoints matter for the target devices?
-->

### Interaction Patterns

| Pattern Category | Recommended Approach | Rationale |
|---|---|---|
| **Navigation** | {{nav_pattern}} | {{nav_rationale}} |
| **Forms and Input** | {{form_pattern}} | {{form_rationale}} |
| **Feedback and Notifications** | {{feedback_pattern}} | {{feedback_rationale}} |
| **Error States** | {{error_pattern}} | {{error_rationale}} |
| **Loading States** | {{loading_pattern}} | {{loading_rationale}} |
| **Empty States** | {{empty_state_pattern}} | {{empty_state_rationale}} |
| **Data Display** | {{data_display_pattern}} | {{data_display_rationale}} |
| **Search and Filter** | {{search_pattern}} | {{search_rationale}} |

### Information Architecture Approach

<!--
  How is content organized? What mental model should the structure reflect?
  Consider: task-based vs object-based, flat vs hierarchical, progressive disclosure.
-->

{{information_architecture_description}}

### Responsive Design Strategy

| Breakpoint | Target Devices | Layout Approach |
|---|---|---|
| **Mobile** (< 768px) | {{mobile_devices}} | {{mobile_layout}} |
| **Tablet** (768px - 1024px) | {{tablet_devices}} | {{tablet_layout}} |
| **Desktop** (> 1024px) | {{desktop_devices}} | {{desktop_layout}} |

**Primary Target:** {{primary_device_context}}
<!-- Which device context do the personas use most? Design for that first. -->

### Brand Alignment

<!--
  How does this initiative's UX relate to existing brand guidelines?
  Note: this is not visual design -- it is about tone, density, formality, and
  the emotional register of the experience.
-->

- **Tone of Voice:** {{tone_of_voice}}
- **Visual Density:** {{visual_density}}
- **Formality Level:** {{formality_level}}
- **Design System Reference:** {{design_system_ref}}

### Design System and Component References

| Component Need | Existing Component | Gap / Customization Required |
|---|---|---|
| {{component_need_1}} | {{existing_or_none}} | {{gap_description}} |
| {{component_need_2}} | {{existing_or_none}} | {{gap_description}} |
| {{component_need_3}} | {{existing_or_none}} | {{gap_description}} |
| {{component_need_4}} | {{existing_or_none}} | {{gap_description}} |

---

## 5. Key UX Principles

<!--
  Define 3-5 UX principles SPECIFIC to this initiative. These are not generic
  platitudes ("be user-friendly") -- they are opinionated design guardrails
  that help the team make trade-off decisions.

  A good UX principle:
  - Is specific enough that its opposite is also a valid choice
  - Has clear implications for what we WILL and WILL NOT do
  - Can be used to settle design disagreements
  - References the personas and journeys defined above

  Example of a BAD principle: "The system should be easy to use."
  Example of a GOOD principle: "Favor progressive disclosure over comprehensive
  dashboards -- our primary persona (field technician) needs the next action,
  not the full picture."

  QUESTIONS TO ASK:
  - When two design options conflict, what principle should break the tie?
  - What would a user of this system say makes it feel different from competitors?
  - Which persona's workflow should the default experience optimize for?
  - What are we willing to sacrifice (information density, feature discoverability,
    flexibility) in service of the primary experience goal?
-->

### Principle 1: {{principle_1_name}}

**Statement:** {{principle_1_statement}}

**Rationale:** {{principle_1_rationale}}

**Implications:**
- We WILL: {{principle_1_will}}
- We WILL NOT: {{principle_1_will_not}}

**Traces to Persona:** {{principle_1_persona_link}}

---

### Principle 2: {{principle_2_name}}

**Statement:** {{principle_2_statement}}

**Rationale:** {{principle_2_rationale}}

**Implications:**
- We WILL: {{principle_2_will}}
- We WILL NOT: {{principle_2_will_not}}

**Traces to Persona:** {{principle_2_persona_link}}

---

### Principle 3: {{principle_3_name}}

**Statement:** {{principle_3_statement}}

**Rationale:** {{principle_3_rationale}}

**Implications:**
- We WILL: {{principle_3_will}}
- We WILL NOT: {{principle_3_will_not}}

**Traces to Persona:** {{principle_3_persona_link}}

---

### Principle 4: {{principle_4_name}}

**Statement:** {{principle_4_statement}}

**Rationale:** {{principle_4_rationale}}

**Implications:**
- We WILL: {{principle_4_will}}
- We WILL NOT: {{principle_4_will_not}}

**Traces to Persona:** {{principle_4_persona_link}}

---

### Principle 5: {{principle_5_name}}

**Statement:** {{principle_5_statement}}

**Rationale:** {{principle_5_rationale}}

**Implications:**
- We WILL: {{principle_5_will}}
- We WILL NOT: {{principle_5_will_not}}

**Traces to Persona:** {{principle_5_persona_link}}

<!--
  NOTE: 3 principles minimum, 5 maximum. Delete unused principle blocks.
  More than 5 means the principles are too granular to serve as decision tools.
-->

---

## 6. Competitive UX Analysis

<!--
  Brief comparison of how competitors (or analogous products) handle the same
  user experience. This is NOT a full competitive analysis -- that belongs in
  the product-brief. This focuses specifically on UX patterns, interaction
  quality, and accessibility posture.

  QUESTIONS TO ASK:
  - What do competitors do well in the UX space that we should learn from?
  - What do they do poorly that represents an opportunity for us?
  - Are there interaction patterns that users expect because competitors set the norm?
  - How do competitors handle accessibility?
-->

| Competitor / Analog | UX Strengths | UX Weaknesses | What We Can Learn |
|---|---|---|---|
| {{competitor_1}} | {{strengths_1}} | {{weaknesses_1}} | {{learning_1}} |
| {{competitor_2}} | {{strengths_2}} | {{weaknesses_2}} | {{learning_2}} |
| {{competitor_3}} | {{strengths_3}} | {{weaknesses_3}} | {{learning_3}} |

**User Expectations Set by Market:**
<!-- What patterns do users already expect because every competitor does them? -->

{{market_expectations}}

**Differentiation Opportunity:**
<!-- Where can our UX be meaningfully better, not just different? -->

{{differentiation_opportunity}}

---

## 7. UX Risk Register

<!--
  UX-specific risks that could undermine the initiative's user experience.
  These are distinct from technical or business risks -- they focus on
  adoption, usability, accessibility compliance, and user satisfaction.

  Common UX risks to consider:
  - Users expect pattern X but we are building pattern Y
  - Accessibility compliance gap between target and current capabilities
  - Unfamiliar interaction pattern that requires user learning
  - Performance constraints that degrade perceived responsiveness
  - Persona assumptions based on insufficient research
  - Conflict between persona needs that has no clean resolution
  - Device/browser support gaps for target user population
-->

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| UXR-01 | {{ux_risk_1}} | High / Medium / Low | High / Medium / Low | {{ux_risk_1_mitigation}} | {{ux_risk_1_owner}} |
| UXR-02 | {{ux_risk_2}} | High / Medium / Low | High / Medium / Low | {{ux_risk_2_mitigation}} | {{ux_risk_2_owner}} |
| UXR-03 | {{ux_risk_3}} | High / Medium / Low | High / Medium / Low | {{ux_risk_3_mitigation}} | {{ux_risk_3_owner}} |
| UXR-04 | {{ux_risk_4}} | High / Medium / Low | High / Medium / Low | {{ux_risk_4_mitigation}} | {{ux_risk_4_owner}} |
| UXR-05 | {{ux_risk_5}} | High / Medium / Low | High / Medium / Low | {{ux_risk_5_mitigation}} | {{ux_risk_5_owner}} |

**Top Risk Summary:**
<!-- Which 1-2 risks are most likely to derail UX quality? What is the escalation path? -->

{{top_risk_summary}}

---

## 8. Next Steps

After ux-brief.md is completed and approved:

1. **Handoff to Zoya** -- Zoya leads `product-brief.md` with Nora co-spawned for persona validation and UX alignment. The personas, journeys, and principles from this brief become input constraints for the product brief.
2. **Update status.yaml** -- `ux_brief.status: "completed"`
3. **Carry forward** -- The persona prioritization, accessibility requirements, and UX principles in this document are binding context for all subsequent shaping documents. Zoya and Paulo should reference specific sections when making product and architecture decisions.
4. **Surface impact items** -- Any unresolved risks (Section 7) or open questions (Section 9 self-evaluation) with severity HIGH must be added to the impact backlog and resolved before the planning-package gate.

**Path 1 Document Sequence:**
```
ux-brief (this, Nora) -> product-brief (Zoya + Nora) -> functional-spec (Zoya + Nora + Paulo) -> design-spec (Paulo + Axel) -> planning-package (Soren + Zoya + Paulo)
```

---

## 9. Self-Evaluation

<!--
  Nora appends this section upon completion. It is a structured reflection
  that helps downstream agents (Zoya, Paulo) understand the confidence level
  of the UX artifacts and where open questions remain.

  This section is required by REQ-F-032 (Self-Evaluation Summary).
-->

### Key Decisions Made

| # | Decision | Alternatives Considered | Rationale |
|---|---|---|---|
| 1 | {{decision_1}} | {{alternatives_1}} | {{rationale_1}} |
| 2 | {{decision_2}} | {{alternatives_2}} | {{rationale_2}} |
| 3 | {{decision_3}} | {{alternatives_3}} | {{rationale_3}} |

### Assumptions

<!--
  What did we assume to be true without direct evidence? Each assumption is
  a potential source of rework if proven wrong.
-->

| # | Assumption | Confidence | Validation Plan |
|---|---|---|---|
| 1 | {{assumption_1}} | High / Medium / Low | {{validation_1}} |
| 2 | {{assumption_2}} | High / Medium / Low | {{validation_2}} |
| 3 | {{assumption_3}} | High / Medium / Low | {{validation_3}} |

### Open Questions

<!--
  What could Nora not resolve? These must be addressed in downstream documents
  or flagged as risks. Include WHO should answer each question.
-->

| # | Question | Recommended Owner | Blocks |
|---|---|---|---|
| 1 | {{open_question_1}} | {{owner_1}} | {{blocks_1}} |
| 2 | {{open_question_2}} | {{owner_2}} | {{blocks_2}} |
| 3 | {{open_question_3}} | {{owner_3}} | {{blocks_3}} |

### Confidence Assessment

**Overall UX Brief Confidence:** {{overall_confidence}}
<!-- High: strong user research backing. Medium: reasonable assumptions, some gaps. Low: significant unknowns remaining. -->

**Weakest Section:** {{weakest_section}}
**Why:** {{weakest_rationale}}
