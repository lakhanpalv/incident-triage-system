# Centralized Template Storage

This folder contains all templates used by myArchitecture mode for generating specifications and documents.

## Folder Structure

```
templates/
├── spec-templates/          # Specification document templates
│   ├── product-brief-description.md
│   ├── requirements.md
│   ├── design.md
│   ├── discovery.md
│   ├── tasks.md
│   ├── tests.md
│   ├── conceptual-architecture.md
│   ├── logical-architecture.md
│   ├── architecture-decision-record.md
│   ├── meta.json
│   └── status.yaml              # Spec workflow status tracking
│
├── steering-templates/      # Decision record and governance templates
│   ├── adr-template/
│   │   └── adr-template.md      # Architecture Decision Record (Tier 1)
│   ├── pdr-template/
│   │   └── pdr-template.md      # Product Decision Record (Tier 2)
│   ├── cdr-template/
│   │   └── cdr-template.md      # Context Decision Record (Tier 3)
│   ├── constitution.md          # Project governance document
│   └── decision-records.yaml    # Decision records registry
│
└── README.md                # This file
```

## Template Variables

All templates support variable substitution using the `{{variableName}}` syntax.

### Common Variables

- `{{specName}}` - The name of the specification
- `{{currentDate}}` - Current date in readable format (e.g., "January 15, 2024")
- `{{createdDate}}` - When the document was created (ISO format)
- `{{isoDate}}` - ISO 8601 formatted date
- `{{title}}` - Document title
- `{{date}}` - Generic date field
- `{{id}}` - Unique identifier

## Specification Templates

Located in `spec-templates/` folder:

1. **product-brief-description.md** - Initial product vision and objectives
2. **requirements.md** - Product requirements document (PRD)
3. **design.md** - Architecture and design specification
4. **discovery.md** - Brownfield analysis and current state assessment
5. **tasks.md** - Epics, user stories, and task breakdown
6. **tests.md** - Test specifications and coverage analysis
7. **conceptual-architecture.md** - High-level system architecture
8. **logical-architecture.md** - Detailed component interactions
9. **architecture-decision-record.md** - Architecture decisions for specs
10. **meta.json** - Specification metadata and state tracking
11. **status.yaml** - Spec workflow phase and progress tracking

## Decision Record Templates

Located in `steering-templates/` folder:

### Architecture Decision Records (ADR)
**File:** `adr-template/adr-template.md`

Architecture decisions at the system level. Used for fundamental technology and design choices.

### Product Decision Records (PDR)
**File:** `pdr-template/pdr-template.md`

Product-level decisions covering strategy, features, and user experience.

### Context Decision Records (CDR)
**File:** `cdr-template/cdr-template.md`

Context decisions for AI/agent behavior, constraints, and automation rules.

### Constitution
**File:** `constitution.md`

Project governance document containing:
- Product context (vision, stakeholders, success metrics)
- Technology stack documentation
- Project structure and conventions

### Decision Records Registry
**File:** `decision-records.yaml`

Central registry of all decision records (ADR/PDR/CDR) and their connections to specifications.

**Key sections:**
- `metadata` - Version, creation date, last update
- `records` - List of all decision records with status and descriptions
- `specs` - Specifications and their linked decision records

**Supported Variables:**
- `{{createdDate}}` - When decision records were initialized
- `{{currentDate}}` - Current date

**Usage:** 
- Automatically generated during decision record creation
- Track which decisions apply to each specification
- Provides bi-directional linking between decisions and specs

## Customization

### How to Customize Templates

1. Templates copied to workspace are in `.myArchitecture/prompts/templates/`
2. Customize templates directly in your workspace
3. Future specifications will use your customized templates
4. Restore defaults by deleting workspace templates (extension defaults will be used)

### Best Practices

- Keep placeholder variables (e.g., `{{specName}}`) for dynamic content
- Document custom sections with comments
- Test customized templates with a new spec before rolling out
- Version control your customized templates (optional but recommended)

## Existing Prompts

The root `/prompts/` folder contains existing prompt files (archaeology.prompt.md, design.prompt.md, requirements.prompt.md, etc.) that are used for AI-guided spec generation. These are separate from the templates and are not modified as part of template centralization.

**Template Storage does NOT affect existing prompts** - both coexist.
