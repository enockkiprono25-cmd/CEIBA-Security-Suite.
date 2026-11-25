"""
CEIBA Academic Teaching Engine V2

Adds concept-level teaching while preserving
the existing V1 whole-unit and assignment functions.

Uses Python standard library only.
"""

import re

from academic.teaching_engine import (
    TOPIC_MAP,
    ASSIGNMENT_PAGES,
    extract_pages,
    clean_lines,
    detect_whole_unit_request,
    detect_assignment_request,
    identify_topics,
    teach_whole_unit,
    teach_assignment,
    format_topic_content,
)


CONCEPT_MAP = [
    {
        "title": "Information Security Governance",
        "keywords": [
            "information security governance",
            "security governance",
            "corporate governance"
        ],
        "pages": [2, 3, 4, 8, 9],
        "explanation": (
            "Information security governance is the way an "
            "organization directs and oversees the protection "
            "of its information. It ensures that security "
            "activities support organizational objectives, "
            "resources are used responsibly and information "
            "risks are managed."
        ),
        "example": (
            "Illustrative example: A university establishes "
            "security policies, assigns responsibility for "
            "protecting student records and monitors whether "
            "its security controls support its operations."
        ),
        "check": (
            "Why should information security decisions be "
            "connected to an organization's objectives?"
        )
    },
    {
        "title": "Strategic Alignment",
        "keywords": [
            "strategic alignment",
            "alignment with business strategy"
        ],
        "pages": [8],
        "explanation": (
            "Strategic alignment means ensuring that "
            "information security activities support the "
            "organization's overall strategy and objectives. "
            "Security should contribute to organizational "
            "goals rather than operate independently."
        ),
        "example": (
            "Illustrative example: If a university plans to "
            "expand online learning, its security planning "
            "should consider protecting student accounts "
            "and learning information."
        ),
        "check": (
            "How can an information security programme "
            "support an organization's strategic objectives?"
        )
    },
    {
        "title": "Risk Management",
        "keywords": [
            "risk management",
            "security risk management"
        ],
        "pages": [3, 8, 9],
        "explanation": (
            "Risk management involves identifying and "
            "addressing risks that could affect an "
            "organization's information and services. "
            "Information security governance ensures that "
            "appropriate measures are used to manage "
            "these risks."
        ),
        "example": (
            "Illustrative example: An organization identifies "
            "unauthorized access to student records as a risk "
            "and introduces suitable access controls."
        ),
        "check": (
            "Why should an organization identify information "
            "security risks before choosing safeguards?"
        )
    },
    {
        "title": "Social Engineering",
        "keywords": [
            "social engineering",
            "human side of security",
            "human side of breaking into a computer system"
        ],
        "pages": [26],
        "explanation": (
            "Social engineering is the manipulation or "
            "deception of people to obtain information or "
            "gain unauthorized access to systems. Instead "
            "of relying only on technical weaknesses, it "
            "takes advantage of human trust, mistakes or "
            "lack of security awareness."
        ),
        "example": (
            "Illustrative example: Someone impersonates "
            "a university IT employee and asks a student "
            "to disclose confidential account information. "
            "The student should verify the request through "
            "an official communication channel."
        ),
        "check": (
            "Why is security awareness important in defending "
            "an organization against social engineering?"
        )
    },
    {
        "title": "Phishing",
        "keywords": [
            "phishing",
            "phishing attacks"
        ],
        "pages": [26, 33],
        "explanation": (
            "Phishing is a form of social engineering in "
            "which someone uses deceptive electronic "
            "communications to trick people into revealing "
            "information or taking an unsafe action."
        ),
        "example": (
            "Illustrative example: A student receives a "
            "message pretending to come from a university "
            "portal and requesting account details. The "
            "student should verify the sender and use the "
            "official university website."
        ),
        "check": (
            "What makes phishing an example of social "
            "engineering?"
        )
    },
    {
        "title": "Cloud Data Ownership",
        "keywords": [
            "cloud data ownership",
            "data ownership",
            "ownership of cloud data"
        ],
        "pages": [21],
        "explanation": (
            "Cloud data ownership concerns who has rights "
            "and responsibilities over information stored "
            "with a cloud service provider. Organizations "
            "should understand ownership arrangements "
            "and the terms governing their information."
        ),
        "example": (
            "Illustrative example: A university stores "
            "student records using an external cloud "
            "provider. It should understand its rights "
            "over those records and the provider's "
            "responsibilities."
        ),
        "check": (
            "Why should an organization examine data "
            "ownership terms before selecting a cloud provider?"
        )
    },
    {
        "title": "Cloud Data Location",
        "keywords": [
            "cloud data location",
            "data location",
            "location of cloud data"
        ],
        "pages": [22],
        "explanation": (
            "Cloud data location concerns where information "
            "is physically stored and processed. Cloud "
            "services may distribute or replicate information "
            "across different locations, which can create "
            "privacy and legal considerations."
        ),
        "example": (
            "Illustrative example: An organization should "
            "ask a cloud provider which countries may store "
            "its information and what legal requirements "
            "may apply."
        ),
        "check": (
            "Why can the physical location of cloud data "
            "matter to an organization?"
        )
    },
    {
        "title": "Data Breach",
        "keywords": [
            "data breach",
            "cloud data breach"
        ],
        "pages": [19],
        "explanation": (
            "A data breach occurs when information is "
            "accessed, disclosed or exposed without "
            "authorization. In cloud environments, a "
            "breach can potentially affect information "
            "belonging to multiple users."
        ),
        "example": (
            "Illustrative example: Confidential records "
            "stored by an organization become accessible "
            "to unauthorized people."
        ),
        "check": (
            "Why can a cloud data breach affect more than "
            "one user?"
        )
    },
    {
        "title": "Cloud Security Safeguards",
        "keywords": [
            "cloud security safeguards",
            "cloud safeguards",
            "securing the cloud"
        ],
        "pages": [20, 23],
        "explanation": (
            "Cloud security safeguards are measures used "
            "to protect information and accounts when "
            "using cloud services. The lecture discusses "
            "precautions that users can take to protect "
            "their stored information."
        ),
        "example": (
            "Illustrative example: An organization can "
            "establish backup procedures and use appropriate "
            "account protection measures."
        ),
        "check": (
            "Why should an organization have safeguards "
            "for information stored in cloud services?"
        )
    },
    {
        "title": "Passive Attacks",
        "keywords": [
            "passive attacks",
            "passive attack"
        ],
        "pages": [31, 32],
        "explanation": (
            "A passive attack involves observing or "
            "monitoring information or communications "
            "without directly changing the information "
            "being transmitted. The lecture discusses "
            "network analysis, eavesdropping and "
            "traffic analysis."
        ),
        "example": (
            "Illustrative example: An unauthorized observer "
            "monitors communication patterns to learn "
            "information about an organization's network."
        ),
        "check": (
            "What distinguishes observing network "
            "communications from actively changing them?"
        )
    },
    {
        "title": "Active Attacks",
        "keywords": [
            "active attacks",
            "active attack"
        ],
        "pages": [31, 33, 34],
        "explanation": (
            "An active attack involves an unauthorized "
            "action that changes, disrupts or interferes "
            "with systems, communications or services. "
            "The lecture gives examples including "
            "masquerading, message modification and "
            "denial of service."
        ),
        "example": (
            "Illustrative example: An unauthorized person "
            "interferes with an organization's online "
            "service so legitimate users cannot access it."
        ),
        "check": (
            "How does an active attack differ from a "
            "passive attack?"
        )
    },
    {
        "title": "Brute-Force Attack",
        "keywords": [
            "brute-force attack",
            "brute force attack",
            "brute force"
        ],
        "pages": [33],
        "explanation": (
            "A brute-force attack involves repeated attempts "
            "to guess credentials or passwords. Your lecture "
            "identifies it as an example of an active attack."
        ),
        "example": (
            "Illustrative example: An account may be exposed "
            "when weak passwords and inadequate account "
            "protection allow repeated guessing attempts."
        ),
        "check": (
            "Why are strong passwords and appropriate "
            "account protections important?"
        )
    },
    {
        "title": "Denial of Service",
        "keywords": [
            "denial of service",
            "dos attack"
        ],
        "pages": [34],
        "explanation": (
            "A denial-of-service attack attempts to make "
            "a computer system or service unavailable "
            "to legitimate users. It affects the "
            "availability of information services."
        ),
        "example": (
            "Illustrative example: Students cannot access "
            "an online learning portal because the service "
            "is experiencing a denial-of-service incident."
        ),
        "check": (
            "Which information security objective is "
            "directly affected by denial of service?"
        )
    },
    {
        "title": "Incident Response",
        "keywords": [
            "incident response",
            "incident handling",
            "security incident response",
            "incident response lifecycle",
            "incident response stages",
            "stages of incident response"
        ],
        "pages": [12, 13],
        "explanation": (
            "Incident response is the organized process "
            "of preparing for, identifying, managing and "
            "learning from security incidents. The lecture "
            "describes stages including preparation, "
            "detection, containment, recovery and "
            "post-incident review."
        ),
        "example": (
            "Illustrative example: After discovering "
            "unauthorized access to an account, an "
            "organization follows its incident response "
            "process to investigate and restore secure "
            "operations."
        ),
        "check": (
            "Why is a post-incident review useful?"
        )
    },
    {
        "title": "Access Controls",
        "keywords": [
            "access controls",
            "access control",
            "general access control policies",
            "controlling access to information resources",
            "unauthorized access",
            "prevent unauthorized access",
            "preventing unauthorized access",
            "reduce unauthorized access",
            "reducing unauthorized access",
            "restrict unauthorized access",
            "restricting unauthorized access"
        ],
        "pages": [16],
        "explanation": (
            "Access controls determine who can access "
            "information and what actions they are "
            "permitted to perform. Your lecture distinguishes "
            "mandatory access controls from discretionary "
            "access controls."
        ),
        "example": (
            "Illustrative example: A university may allow "
            "lecturers to access course records while "
            "restricting access to confidential student "
            "information."
        ),
        "check": (
            "Why should access to sensitive information "
            "be controlled?"
        )
    },

    # Additional concepts from lecture pages 11-36
    {'title': 'Security Objectives',
 'keywords': ['information security objectives',
              'objectives of information security',
              'security objectives'],
 'pages': [11],
 'explanation': 'Information security objectives describe what an '
                'organization wants to achieve when protecting information. '
                'The lecture identifies availability, integrity, '
                'confidentiality, legal and regulatory conformity, and '
                'protection of personal information.',
 'example': 'Illustrative example: A university protects examination '
            'records, maintains system availability and follows applicable '
            'information-handling requirements.',
 'check': 'Name three information security objectives identified in the '
          'lecture.'},
{'title': 'Confidentiality',
 'keywords': ['confidentiality',
              'information confidentiality',
              'confidential information'],
 'pages': [11],
 'explanation': 'Confidentiality means protecting sensitive information from '
                'disclosure to people who are not authorized to access it.',
 'example': 'Illustrative example: A university restricts access to private '
            'student records to authorized staff.',
 'check': 'Why should sensitive information only be accessible to authorized '
          'people?'},
{'title': 'Integrity',
 'keywords': ['integrity', 'information integrity', 'data integrity'],
 'pages': [11],
 'explanation': 'Integrity means preserving the correctness and '
                'trustworthiness of information and preventing improper or '
                'unauthorized changes.',
 'example': 'Illustrative example: Examination marks should remain accurate '
            'and only be changed through an authorized process.',
 'check': 'Why is maintaining the integrity of examination records '
          'important?'},
{'title': 'Availability',
 'keywords': ['availability',
              'information availability',
              'system availability'],
 'pages': [11],
 'explanation': 'Availability means ensuring that information and '
                'information systems remain accessible when authorized users '
                'need them.',
 'example': 'Illustrative example: Students should be able to access an '
            'online learning platform when they need course materials.',
 'check': 'What could happen if an important information system becomes '
          'unavailable?'},
{'title': 'Information Security Management Elements',
 'keywords': ['information security management elements',
              'elements of information security management',
              'key elements of security management'],
 'pages': [12],
 'explanation': 'The lecture identifies senior management support, policies '
                'and procedures, clearly assigned responsibilities, security '
                'awareness and education, monitoring and compliance, and '
                'incident handling and response.',
 'example': 'Illustrative example: An organization establishes security '
            'policies, trains employees, assigns responsibilities and '
            'monitors compliance.',
 'check': 'List four elements of information security management from the '
          'lecture.'},
{'title': 'Security Roles and Responsibilities',
 'keywords': ['security roles and responsibilities',
              'information security roles',
              'security responsibilities',
              'roles in information security'],
 'pages': [14],
 'explanation': 'Information security responsibilities are distributed among '
                'organizational roles, including executive management, '
                'security officers, process owners, data owners, users, '
                'developers and auditors.',
 'example': 'Illustrative example: A data owner makes decisions concerning '
            'an information asset, while an auditor independently examines '
            'relevant controls.',
 'check': 'Why should information security responsibilities be clearly '
          'assigned?'},
{'title': 'Information Asset Inventory and Classification',
 'keywords': ['information asset inventory',
              'asset inventory',
              'information asset classification',
              'asset classification'],
 'pages': [15],
 'explanation': 'An information asset inventory identifies assets an '
                'organization needs to protect. The lecture highlights '
                'recording asset identity, location, security or risk '
                'classification, asset group and owner.',
 'example': 'Illustrative example: A university records its student '
            'database, its location, its classification and its responsible '
            'owner.',
 'check': 'Name four details recorded when identifying an information asset.'},
{'title': 'Mandatory Access Control',
 'keywords': ['mandatory access control', 'mandatory access controls'],
 'pages': [16],
 'explanation': 'Mandatory Access Control enforces an organizational '
                'security policy when determining access to information '
                'resources. The lecture relates it to comparing the '
                'sensitivity of information resources.',
 'example': 'Illustrative example: An organization applies centrally defined '
            'security classifications when deciding who may access '
            'particular records.',
 'check': 'How does Mandatory Access Control relate to organizational '
          'security policy?'},
{'title': 'Discretionary Access Control',
 'keywords': ['discretionary access control',
              'discretionary access controls'],
 'pages': [16],
 'explanation': 'Discretionary Access Control allows the data owner to '
                'exercise discretion over how information resources are '
                'shared.',
 'example': 'Illustrative example: A document owner grants selected '
            'colleagues permission to access a document.',
 'check': 'What role does the data owner have in Discretionary Access '
          'Control?'},
{'title': 'Privacy Impact Assessment',
 'keywords': ['privacy impact assessment',
              'privacy impact assessments',
              'privacy impact analysis'],
 'pages': [17],
 'explanation': 'A Privacy Impact Assessment examines how personally '
                'identifiable information is associated with business '
                'processes. The lecture highlights documenting collection, '
                'use, disclosure and destruction, establishing '
                'accountability, and understanding privacy risks.',
 'example': 'Illustrative example: Before introducing a student registration '
            'system, a university examines what personal information it '
            'collects and how it will protect it.',
 'check': 'What stages of personal information handling should an assessment '
          'document?'},
{'title': 'Privacy Compliance',
 'keywords': ['privacy compliance',
              'compliance with privacy laws',
              'privacy policy compliance',
              'privacy legal requirements'],
 'pages': [18],
 'explanation': 'Privacy compliance involves identifying applicable '
                'requirements in laws, regulations and contracts, managing '
                'personal data appropriately, adopting suitable security '
                "measures and following the organization's privacy policy.",
 'example': 'Illustrative example: An organization reviews its personal-data '
            'procedures against the privacy requirements applicable to its '
            'operations.',
 'check': 'Where can an organization identify its privacy requirements?'},
{'title': 'Cloud Data Backup',
 'keywords': ['cloud data backup',
              'cloud backups',
              'data backup in cloud',
              'cloud backup'],
 'pages': [20],
 'explanation': 'Data backup is one of the cloud security safeguards '
                'identified in the lecture. Backups should be updated '
                'regularly to support recovery when information becomes '
                'unavailable or is lost.',
 'example': 'Illustrative example: An organization maintains regularly '
            'updated backup copies of important business information.',
 'check': 'Why should cloud data backups be updated regularly?'},
{'title': 'Technical Security Exposures',
 'keywords': ['technical security exposures', 'technical exposures'],
 'pages': [25],
 'explanation': 'Technical security exposures are weaknesses or threats '
                'associated with technology and information systems. The '
                'lecture lists data leakage, viruses, worms, Trojan horses, '
                'backdoors, logic bombs and denial of service among its '
                'examples.',
 'example': 'Illustrative example: An organization reviews its systems for '
            'weaknesses and applies appropriate security controls.',
 'check': 'Identify four technical exposures listed in the lecture.'},
{'title': 'Remote Access Security Risks',
 'keywords': ['remote access security risks',
              'remote access risks',
              'security risks of remote access'],
 'pages': [27],
 'explanation': 'Remote access risks include malicious third parties, '
                'misconfigured communications software or devices, '
                'insufficiently secured host systems, denial of service and '
                "physical security issues affecting remote users' computers.",
 'example': 'Illustrative example: An organization reviews remote-working '
            'arrangements to ensure approved devices and systems are '
            'appropriately protected.',
 'check': 'Identify three remote access security risks discussed in the '
          'lecture.'},
{'title': 'Wireless Security Requirements',
 'keywords': ['wireless security requirements',
              'wireless network security requirements'],
 'pages': [29],
 'explanation': 'The lecture identifies authenticity, nonrepudiation, '
                'accountability and network availability as wireless '
                'security requirements.',
 'example': 'Illustrative example: A wireless network should support '
            'reliable availability and accountability for relevant actions.',
 'check': 'List the four wireless security requirements identified in the '
          'lecture.'},
{'title': 'Wireless Security Threats',
 'keywords': ['wireless security threats',
              'wireless threats',
              'threats to wireless networks'],
 'pages': [28, 30],
 'explanation': 'Wireless environments face threats including malicious '
                'hackers, industrial espionage, malicious code, employee '
                'sabotage, theft, infrastructure failures and threats to '
                'personal privacy. The lecture also discusses war chalking.',
 'example': 'Illustrative example: An organization assesses wireless network '
            'risks and applies suitable security controls.',
 'check': 'Identify four wireless security threats discussed in the lecture.'},
{'title': 'Message Modification',
 'keywords': ['message modification',
              'modification of messages',
              'message tampering'],
 'pages': [33],
 'explanation': 'Message modification is an active attack involving '
                'unauthorized changes to a message. The lecture also '
                'mentions deletion, changes to message sequence and delaying '
                'transmission.',
 'example': 'Illustrative example: A security incident involves an '
            'unauthorized alteration of information while it is being '
            'transmitted.',
 'check': 'Why is unauthorized message modification considered an active '
          'attack?'},
{'title': 'Impact of Internet Attacks',
 'keywords': ['impact of internet attacks', "impacts of internet attacks",
              'effects of internet attacks',
              'consequences of internet attacks',
              'threat impact'],
 'pages': [35],
 'explanation': 'Internet attacks can cause financial losses, recovery '
                'costs, information loss, loss of trade secrets, '
                'reputational damage, degraded network performance, legal or '
                'regulatory problems and failure to meet contractual '
                'commitments.',
 'example': 'Illustrative example: A security incident interrupts services '
            'and creates recovery costs and reputational harm.',
 'check': 'Identify four possible impacts of Internet attacks from the '
          'lecture.'},
{'title': 'Causes of Internet Attacks',
 'keywords': ['causes of internet attacks',
              'causal factors for internet attacks',
              'reasons for internet attacks'],
 'pages': [36],
 'explanation': 'The lecture identifies contributing factors including the '
                'availability of attack tools and techniques, lack of '
                'security awareness and training, exploitation of '
                'vulnerabilities and inadequate firewall security.',
 'example': 'Illustrative example: An organization reduces exposure by '
            'improving awareness, reviewing vulnerabilities and maintaining '
            'appropriate network security controls.',
 'check': 'Name three contributing factors for Internet attacks identified '
          'in the lecture.'}
]


def normalize_text(text):
    """Normalize text for concept matching."""

    return re.sub(
        r"\s+",
        " ",
        re.sub(r"[^a-z0-9\s-]", " ", text.lower())
    ).strip()


def identify_concepts(question):
    """Find concepts in question order and avoid redundant matches."""

    normalized = normalize_text(question)
    matches = []

    for concept in CONCEPT_MAP:
        score = 0
        first_position = len(normalized)

        for keyword in concept["keywords"]:
            keyword = normalize_text(keyword)

            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(keyword)
                + r"(?![a-z0-9])"
            )

            match = re.search(pattern, normalized)

            if match:
                score = max(score, len(keyword.split()) * 3)
                first_position = min(first_position, match.start())

        if score:
            matches.append((first_position, score, concept))

    # Recognise both concepts when they appear together.
    passive_match = re.search(r"\bpassive\b", normalized)
    active_match = re.search(r"\bactive\b", normalized)
    attacks_match = re.search(r"\battacks?\b", normalized)

    if passive_match and active_match and attacks_match:
        required = {
            "Passive Attacks": passive_match.start(),
            "Active Attacks": active_match.start()
        }

        existing = {item[2]["title"] for item in matches}

        for title, position in required.items():
            if title not in existing:
                concept = next(
                    (item for item in CONCEPT_MAP
                     if item["title"] == title),
                    None
                )

                if concept:
                    matches.append((position, 3, concept))

    # Suppress redundant broad access-control results.
    titles = {item[2]["title"] for item in matches}

    specific_controls = {
        "Mandatory Access Control",
        "Discretionary Access Control"
    }

    if titles.intersection(specific_controls):
        matches = [
            item for item in matches
            if item[2]["title"] != "Access Controls"
        ]

    matches.sort(key=lambda item: (item[0], -item[1]))

    return [concept for position, score, concept in matches]







def retrieve_governance_evidence(pages):
    """Retrieve substantive governance evidence with surrounding context."""

    direct_phrases = [
        "information security governance",
        "security governance",
    ]

    related_phrases = [
        "it governance",
        "business objectives",
        "risk management",
        "strategic alignment",
        "security framework",
        "responsibilities",
    ]

    direct_support_terms = [
        "strategic alignment",
        "risk management",
        "value delivery",
        "performance measurement",
        "resource management",
        "business objectives",
        "security program",
        "security programme",
        "senior management",
        "steering committee",
        "integrity of information",
        "continuity of services",
        "protection of information assets",
        "effective information security",
        "trading partners",
        "customer relationships",
        "organization's reputation",
        "electronic transactions",
    ]

    related_support_terms = [
        "business requirements",
        "process-oriented",
        "best practices",
        "control framework",
        "control objectives",
        "it strategy",
        "it policy",
        "direction and resourcing",
        "executives and board",
        "management decision",
        "formal audits",
        "continuous improvement",
        "risk areas",
        "automated systems",
        "simplify operations",
        "cut costs",
        "increase revenue",
        "information the business needs",
        "achieve its objectives",
    ]

    def collect_context(lines, matcher, window=1):
        """Keep relevant matches and useful surrounding explanations."""

        matched_indices = {
            index
            for index, line in enumerate(lines)
            if matcher(line.lower())
        }

        selected_indices = set()

        for index in matched_indices:
            first = max(0, index - window)
            last = min(len(lines), index + window + 1)
            selected_indices.update(range(first, last))

        excluded_exact = {
            "governance",
            "information",
            "requirements",
            "business",
            "objectives",
            "direction",
            "controls",
            "processes",
            "responsibilities",
        }

        selected = []
        seen = set()

        for index in sorted(selected_indices):
            line = lines[index]
            normalized = line.strip()
            lowered = normalized.lower()

            # Remove copyright, legal and institutional noise.
            if any(term in lowered for term in [
                "copyright",
                "? itgi",
                "governance institute",
                "not for commercial use",
            ]):
                continue

            # Remove isolated extraction fragments from context.
            if (
                index not in matched_indices
                and (
                    len(normalized) < 15
                    or lowered.rstrip(":") in excluded_exact
                )
            ):
                continue

            key = " ".join(lowered.split())

            if key not in seen:
                seen.add(key)
                selected.append(normalized)

        return selected

    direct_results = []
    related_results = []

    for page_number, content in pages.items():
        if not content:
            continue

        lines = clean_lines(content)

        unique_lines = []
        seen = set()

        for line in lines:
            normalized = " ".join(line.split()).strip()
            key = normalized.casefold()

            if normalized and key not in seen:
                seen.add(key)
                unique_lines.append(normalized)

        lines = unique_lines
        text = "\n".join(lines).lower()

        # Exclude legal/front matter without genuine subject matter.
        if (
            ("copyright" in text or "disclaimer" in text)
            and not any(
                phrase in text
                for phrase in [
                    "information security governance",
                    "security governance",
                    "business objectives",
                    "risk management",
                ]
            )
        ):
            continue

        direct_score = sum(
            text.count(phrase) for phrase in direct_phrases
        )

        if direct_score:
            selected = collect_context(
                lines,
                lambda line: (
                    any(phrase in line for phrase in direct_phrases)
                    or any(term in line for term in direct_support_terms)
                ),
                window=1,
            )

            if selected:
                direct_results.append(
                    (direct_score, page_number, selected)
                )

            continue

        # Institutional references alone are not governance evidence.
        substantive_lines = [
            line for line in lines
            if "governance institute" not in line.lower()
        ]

        substantive_text = "\n".join(
            substantive_lines
        ).lower()

        related_score = sum(
            substantive_text.count(phrase)
            for phrase in related_phrases
        )

        related_score += sum(
            substantive_text.count(term)
            for term in related_support_terms
        )

        if related_score:
            selected = collect_context(
                substantive_lines,
                lambda line: (
                    any(
                        phrase in line.lower()
                        for phrase in related_phrases
                    )
                    or any(
                        term in line.lower()
                        for term in related_support_terms
                    )
                ),
                window=1,
            )

            if selected:
                related_results.append(
                    (related_score, page_number, selected)
                )

    direct_results.sort(
        key=lambda item: (-item[0], item[1])
    )

    related_results.sort(
        key=lambda item: (-item[0], item[1])
    )

    direct = [
        (page, lines[:12])
        for score, page, lines in direct_results[:6]
    ]

    related = [
        (page, lines[:12])
        for score, page, lines in related_results[:6]
    ]

    return direct, related



def retrieve_concept_evidence(concept, pages):
    """Retrieve focused evidence while preserving complete concept lists."""

    title = concept["title"]
    evidence = []

    for page_number in concept["pages"]:
        content = pages.get(page_number, "")

        if not content:
            continue

        lines = clean_lines(content)

        if not lines:
            continue

        selected_lines = lines

        if title == "Incident Response" and page_number == 13:
            selected_lines = []

            for raw_line in content.splitlines():
                line = raw_line.strip()
                line = re.sub(r"^[^\w]+", "", line)
                line = re.sub(r"\s+", " ", line).strip()

                if not line or re.fullmatch(r"\d+", line):
                    continue

                if (
                    line.lower() == "preparation"
                    and selected_lines
                    and selected_lines[-1].lower() == "planning and"
                ):
                    selected_lines[-1] = "Planning and preparation"
                    continue

                selected_lines.append(line)

        elif title == "Incident Response" and page_number == 12:
            selected_lines = [
                line for line in lines
                if "incident handling" in line.lower()
                or "incident response" in line.lower()
            ]

        elif title == "Phishing":
            selected_lines = []

            for index, line in enumerate(lines):
                if re.search(r"\bphishing\b", line, re.IGNORECASE):
                    selected_lines.append(line)

                    if page_number == 26:
                        for candidate in lines[index + 1:index + 3]:
                            if candidate not in selected_lines:
                                selected_lines.append(candidate)

                    elif page_number == 33 and index + 1 < len(lines):
                        selected_lines.append(lines[index + 1])

        elif title == "Impact of Internet Attacks" and page_number == 35:
            selected_lines = [
                line for line in lines
                if "internet threats and security" not in line.lower()
            ]

        if selected_lines:
            evidence.append((page_number, selected_lines))

    return evidence
def teach_concept(concept, pages):
    """Generate a focused concept lesson."""

    evidence = retrieve_concept_evidence(concept, pages)

    output = [
        "CEIBA - CONCEPT LESSON",
        "=" * 30,
        "",
        concept["title"],
        "-" * len(concept["title"]),
        "",
        "1. SIMPLE EXPLANATION",
        concept["explanation"],
        "",
    ]

    if concept["title"] == "Incident Response":

        stages = [
            (
                "Planning and preparation",
                "Establish the plans, responsibilities and resources "
                "needed to handle security incidents."
            ),
            (
                "Detection",
                "Recognize signs that a security incident may have occurred."
            ),
            (
                "Initiation",
                "Begin the formal incident-handling process."
            ),
            (
                "Evaluation",
                "Assess the incident and understand its nature and significance."
            ),
            (
                "Containment",
                "Limit the incident's effects and prevent it from spreading further."
            ),
            (
                "Eradication",
                "Address the source or cause of the incident."
            ),
            (
                "Response",
                "Carry out the appropriate actions for managing the incident."
            ),
            (
                "Recovery",
                "Restore affected systems and services to normal operation."
            ),
            (
                "Closure",
                "Conclude the incident-handling case and record its outcome."
            ),
            (
                "Post incident review",
                "Review how the incident was handled and assess the response."
            ),
            (
                "Lessons learned",
                "Use the experience to improve future security preparation and controls."
            ),
        ]

        output.extend([
            "2. UNDERSTANDING THE INCIDENT RESPONSE LIFECYCLE",
            "",
            "Your lecture presents the following 11 stages in this order:",
            "",
        ])

        for number, (stage, explanation) in enumerate(stages, start=1):
            output.append(f"{number}. {stage}")
            output.append("   " + explanation)
            output.append("")

        output.extend([
            "3. INFORMATION FROM YOUR LECTURE",
        ])

        if evidence:
            for page_number, lines in evidence:
                output.append(f"\nPage {page_number}:")
                for line in lines[:20]:
                    output.append("- " + line)
        else:
            output.append("No matching lecture passage was found.")

        output.extend([
            "",
            "4. PRACTICAL ILLUSTRATION",
            (
                "Illustrative example: A university discovers suspicious "
                "activity involving a student account. Its security team "
                "recognizes the incident, begins its incident-handling "
                "process, evaluates the situation, limits the impact, "
                "addresses the problem, restores normal service and "
                "reviews what can be improved."
            ),
            "",
            "5. CHECK YOUR UNDERSTANDING",
            "a) What is the purpose of the preparation stage?",
            "b) How does containment differ from eradication?",
            "c) Why are post-incident review and lessons learned important?",
            "",
            "6. STUDY TIP",
            (
                "Learn the stages in their lecture sequence. Pay particular "
                "attention to the difference between detection, evaluation, "
                "containment, eradication and recovery."
            ),
            "",
            "SOURCE NOTE",
            (
                "The 11 stage names and their order are extracted from "
                "your uploaded lecture. The explanations and practical "
                "illustration are supplementary teaching material."
            ),
        ])

    elif concept["title"] == "Cloud Security Safeguards":

        safeguards = [
            (
                "Data backup",
                "Keep backup copies of important information so it "
                "can be recovered if the original data is lost or "
                "becomes unavailable."
            ),
            (
                "Update backups regularly",
                "Refresh backup copies regularly so they contain "
                "recent information."
            ),
            (
                "Strong passwords",
                "Use strong, unique passwords to make unauthorized "
                "account access more difficult."
            ),
            (
                "Two-step authentication",
                "Use an additional verification step when signing "
                "in, rather than relying only on a password."
            ),
            (
                "Encryption",
                "Use encryption to help protect information from "
                "unauthorized disclosure."
            ),
            (
                "Disciplined online behaviour",
                "Use cloud services carefully and make security-aware "
                "decisions when accessing or sharing information."
            ),
            (
                "Avoid keeping sensitive information on the cloud",
                "Consider the sensitivity of information before "
                "storing it in a cloud service. Assess whether the "
                "service and its protections are suitable."
            ),
            (
                "Read terms and conditions carefully",
                "Understand the provider's conditions, responsibilities "
                "and rules governing the information stored."
            ),
            (
                "Avoid the sharing feature when inappropriate",
                "Be careful with cloud-sharing features because "
                "incorrect sharing permissions can expose information."
            ),
        ]

        output.extend([
            "2. UNDERSTANDING CLOUD SECURITY SAFEGUARDS",
            "",
            "Your lecture identifies the following precautions:",
            "",
        ])

        for number, (name, explanation) in enumerate(safeguards, start=1):
            output.append(f"{number}. {name}")
            output.append("   " + explanation)
            output.append("")

        output.extend([
            "3. INFORMATION FROM YOUR LECTURE",
        ])

        if evidence:
            for page_number, lines in evidence:
                output.append(f"\nPage {page_number}:")
                for line in lines[:20]:
                    output.append("- " + line)
        else:
            output.append("No matching lecture passage was found.")

        output.extend([
            "",
            "4. PRACTICAL ILLUSTRATION",
            (
                "Illustrative example: A university uses a cloud service "
                "to store course documents. It maintains updated backups, "
                "uses strong passwords and two-step authentication, "
                "protects information through encryption, reviews the "
                "provider's terms and checks sharing permissions before "
                "giving students access."
            ),
            "",
            "5. CHECK YOUR UNDERSTANDING",
            "a) Why should cloud backups be updated regularly?",
            "b) How does two-step authentication improve account protection?",
            "c) Why should an organization review cloud-sharing permissions?",
            "d) What is the purpose of encryption?",
            "",
            "6. STUDY TIP",
            (
                "Group the safeguards into data protection, account "
                "protection and responsible cloud-service use. Be able "
                "to explain how each safeguard reduces a security or "
                "privacy risk."
            ),
            "",
            "SOURCE NOTE",
            (
                "The safeguard topics are extracted from your uploaded "
                "lecture. Their explanations and practical illustration "
                "are supplementary teaching material. The lecture's "
                "recommendation about avoiding sensitive cloud storage "
                "is presented as a precaution to evaluate, not as a "
                "universal rule for every cloud service."
            ),
        ])

    elif concept["title"] == "Privacy Impact Assessment":

        stages = [
            (
                "Identify personal information",
                "Determine what personally identifiable information "
                "is associated with the organization's business processes."
            ),
            (
                "Document collection",
                "Record how personal information is collected."
            ),
            (
                "Document use",
                "Record how the organization uses the collected information."
            ),
            (
                "Document disclosure",
                "Record how personal information is shared or disclosed."
            ),
            (
                "Document destruction",
                "Record how personal information is destroyed when it "
                "is no longer required, according to applicable rules."
            ),
            (
                "Establish accountability",
                "Ensure that responsibility for privacy issues is clearly "
                "assigned within the organization."
            ),
            (
                "Inform decisions",
                "Use an understanding of privacy risks and available "
                "mitigation options to guide policy, operations and "
                "system design decisions."
            ),
        ]

        output.extend([
            "2. UNDERSTANDING A PRIVACY IMPACT ASSESSMENT",
            "",
            "A Privacy Impact Assessment examines how an organization "
            "handles personally identifiable information and considers "
            "the privacy risks associated with those activities.",
            "",
            "THE ASSESSMENT PROCESS",
            "",
        ])

        for number, (stage, explanation) in enumerate(stages, start=1):
            output.append(f"{number}. {stage}")
            output.append("   " + explanation)
            output.append("")

        output.extend([
            "3. INFORMATION FROM YOUR LECTURE",
        ])

        if evidence:
            for page_number, lines in evidence:
                output.append(f"\nPage {page_number}:")
                for line in lines[:20]:
                    output.append("- " + line)
        else:
            output.append("No matching lecture passage was found.")

        output.extend([
            "",
            "4. PRACTICAL ILLUSTRATION",
            (
                "Illustrative example: Before introducing an online "
                "student registration system, a university identifies "
                "the personal information involved, documents how it "
                "is collected, used, disclosed and destroyed, assigns "
                "privacy responsibilities and considers risks before "
                "making system-design decisions."
            ),
            "",
            "5. CHECK YOUR UNDERSTANDING",
            "a) What is personally identifiable information?",
            "b) Which four information-handling activities should be documented?",
            "c) Why is accountability important in privacy management?",
            "d) How can a privacy assessment influence system design?",
            "",
            "6. STUDY TIP",
            (
                "Remember the four information-handling activities: "
                "collection, use, disclosure and destruction. Also "
                "remember that the assessment supports accountability "
                "and informed decisions about privacy risks."
            ),
            "",
            "SOURCE NOTE",
            (
                "The assessment requirements are extracted from your "
                "uploaded lecture. The explanations and practical "
                "illustration are supplementary teaching material."
            ),
        ])

    elif concept["title"] == "Security Roles and Responsibilities":

        roles = [
            (
                "IS Security Steering Committee",
                "Coordinates security direction across the organization, "
                "reviews important security priorities and helps align "
                "security activities with organizational objectives."
            ),
            (
                "Executive Management",
                "Provides leadership, approves important security policies, "
                "supports security initiatives and ensures that appropriate "
                "resources are allocated."
            ),
            (
                "Security Advisory Group",
                "Provides advice and recommendations on security issues, "
                "emerging risks, policies and possible improvements."
            ),
            (
                "Chief Privacy Officer (CPO)",
                "Provides leadership on privacy matters, helps oversee "
                "personal-information handling and supports privacy "
                "compliance and accountability."
            ),
            (
                "Chief Security Officer (CSO)",
                "Provides leadership and coordination for the organization's "
                "information security programme, including security strategy "
                "and protection priorities."
            ),
            (
                "Process Owners",
                "Take responsibility for particular organizational processes "
                "and help ensure that security requirements are considered "
                "when those processes are designed and operated."
            ),
            (
                "Information Asset Owners and Data Owners",
                "Help determine how information assets should be classified, "
                "protected and accessed. They make or approve decisions "
                "concerning the information under their responsibility."
            ),
            (
                "Users",
                "Follow security policies, protect their accounts and "
                "credentials, handle information responsibly and report "
                "suspected security incidents."
            ),
            (
                "External Parties",
                "Suppliers, contractors and service providers must meet "
                "applicable security obligations when accessing or handling "
                "the organization's information and systems."
            ),
            (
                "Security Specialists / Advisors",
                "Provide technical or professional security knowledge, "
                "identify weaknesses, recommend safeguards and advise "
                "the organization on security improvements."
            ),
            (
                "IT Developers",
                "Consider security during software design, development, "
                "testing and maintenance, and address identified software "
                "security weaknesses."
            ),
            (
                "IS Auditors",
                "Independently examine information-system controls, review "
                "whether relevant policies and procedures are followed "
                "and report findings."
            ),
        ]

        output.extend([
            "2. UNDERSTANDING SECURITY ROLES AND RESPONSIBILITIES",
            "",
            "Information security is a shared organizational responsibility. "
            "Different positions contribute through leadership, advice, "
            "technical work, responsible system use and independent review.",
            "",
            "THE TWELVE ROLES",
            "",
        ])

        for number, (role, explanation) in enumerate(roles, start=1):
            output.append(f"{number}. {role}")
            output.append("   " + explanation)
            output.append("")

        output.extend([
            "3. INFORMATION FROM YOUR LECTURE",
            "",
        ])

        if evidence:
            for page_number, lines in evidence:
                output.append(f"Page {page_number}:")
                for line in lines[:20]:
                    output.append("- " + line)
        else:
            output.append("No matching lecture passage was found.")

        output.extend([
            "",
            "4. PRACTICAL UNIVERSITY ILLUSTRATION",
            "",
            "Illustrative example: A university protects its student "
            "information system. Executive management supports the "
            "security programme, the CSO coordinates security activities, "
            "the CPO considers privacy, developers maintain the application, "
            "users follow security rules and auditors independently examine "
            "the controls.",
            "",
            "5. CHECK YOUR UNDERSTANDING",
            "",
            "a) What is the difference between the CPO and CSO?",
            "b) Why should information asset ownership be assigned?",
            "c) How do IT developers contribute to information security?",
            "d) Why should IS auditors examine controls independently?",
            "e) Explain why information security is a shared responsibility.",
            "",
            "6. STUDY TIP",
            "",
            "Group the roles into leadership, advice, privacy and security "
            "management, operational responsibility, technical work and "
            "independent auditing. This makes the list easier to remember.",
            "",
            "SOURCE NOTE",
            "",
            "The twelve role names are extracted from your uploaded lecture "
            "(page 14). The responsibility descriptions and university "
            "illustration are supplementary teaching explanations. Actual "
            "duties may differ between organizations.",
        ])

    elif concept["title"] == "Information Security Governance":

        direct_evidence, related_evidence = (
            retrieve_governance_evidence(pages)
        )

        evidence = direct_evidence + related_evidence

        output.extend([
            "2. DIRECT INFORMATION SECURITY GOVERNANCE EVIDENCE",
            "",
        ])

        if direct_evidence:
            for page_number, lines in direct_evidence:
                output.append(f"Page {page_number}:")
                for line in lines:
                    output.append("- " + line)
                output.append("")
        else:
            output.append(
                "No direct information security governance "
                "evidence was identified in this document."
            )

        output.extend([
            "",
            "3. RELATED IT GOVERNANCE MATERIAL",
            "",
        ])

        if related_evidence:
            for page_number, lines in related_evidence:
                output.append(f"Page {page_number}:")
                for line in lines:
                    output.append("- " + line)
                output.append("")
        else:
            output.append(
                "No sufficiently relevant supporting IT governance "
                "material was identified."
            )

        output.extend([
            "",
            "4. PRACTICAL ILLUSTRATION",
            concept["example"],
            "",
            "5. CHECK YOUR UNDERSTANDING",
            concept["check"],
            "",
            "SOURCE NOTE",
            (
                "Direct evidence is drawn from pages that explicitly "
                "address information security governance. Related IT "
                "governance material is presented separately because "
                "IT governance and information security governance "
                "are connected but not identical. The explanation "
                "and practical illustration are supplementary "
                "teaching material."
            ),
        ])

    else:

        output.extend([
            "2. INFORMATION FROM YOUR LECTURE",
        ])

        if evidence:
            for page_number, lines in evidence:
                output.append(f"\nPage {page_number}:")
                for line in lines[:12]:
                    output.append("- " + line)
        else:
            output.append("No matching lecture passage was found.")

        output.extend([
            "",
            "3. PRACTICAL ILLUSTRATION",
            concept["example"],
            "",
            "4. CHECK YOUR UNDERSTANDING",
            concept["check"],
            "",
            "SOURCE NOTE",
            (
                "The simple explanation and practical illustration "
                "are supplementary teaching material. The lecture "
                "evidence above is extracted from your uploaded "
                "document."
            ),
        ])

    if evidence:
        source_pages = [
            str(page_number)
            for page_number, lines in evidence
        ]

        output.extend([
            "",
            "Sources: " + ", ".join(
                "PAGE " + page for page in source_pages
            )
        ])

    return "\n".join(output)
def teach_multiple_concepts(concepts, pages):
    """Explain multiple identified concepts without assuming they are comparable."""

    if not concepts:
        return ""

    if len(concepts) == 1:
        return teach_concept(concepts[0], pages)

    output = [
        "CEIBA - RELATED CONCEPTS",
        "=" * 34,
        "",
        "Your question touches on several concepts.",
        "Here is an explanation of each one.",
        ""
    ]

    for number, concept in enumerate(concepts, start=1):

        output.extend([
            f"CONCEPT {number}: {concept['title']}",
            "",
            "EXPLANATION:",
            concept["explanation"],
            "",
            "LECTURE EVIDENCE:"
        ])

        evidence = retrieve_concept_evidence(concept, pages)

        if evidence:
            for page_number, lines in evidence:
                output.append(f"Page {page_number}:")

                for line in lines[:8]:
                    output.append("- " + line)
        else:
            output.append(
                "No readable evidence was retrieved from the listed pages."
            )

        output.extend([
            "",
            "PRACTICAL ILLUSTRATION:",
            concept["example"],
            "",
            "CHECK YOUR UNDERSTANDING:",
            concept["check"],
            "",
            "-" * 45,
            ""
        ])

    output.extend([
        "STUDY NOTE:",
        "These concepts were identified in your question.",
        "Review their individual explanations before drawing",
        "comparisons or conclusions between them.",
        "",
        "SOURCE NOTE:",
        "Explanations and illustrations are teaching support.",
        "Lecture evidence is displayed under each concept."
    ])

    return "\n".join(output)


def teach_attack_comparison(pages):
    """Compare passive and active attacks using lecture evidence."""

    passive = next(
        item for item in CONCEPT_MAP
        if item["title"] == "Passive Attacks"
    )

    active = next(
        item for item in CONCEPT_MAP
        if item["title"] == "Active Attacks"
    )

    output = [
        "CEIBA - CONCEPT COMPARISON",
        "=" * 38,
        "",
        "PASSIVE ATTACKS VS ACTIVE ATTACKS",
        "",
        "1. PASSIVE ATTACKS",
        passive["explanation"],
        "",
        "Lecture evidence:"
    ]

    passive_evidence = retrieve_concept_evidence(
        passive, pages
    )

    for page_number, lines in passive_evidence:
        output.append(f"Page {page_number}:")
        for line in lines[:12]:
            output.append("- " + line)

    output.extend([
        "",
        "2. ACTIVE ATTACKS",
        active["explanation"],
        "",
        "Lecture evidence:"
    ])

    active_evidence = retrieve_concept_evidence(
        active, pages
    )

    for page_number, lines in active_evidence:
        output.append(f"Page {page_number}:")
        for line in lines[:12]:
            output.append("- " + line)

    output.extend([
        "",
        "3. KEY DIFFERENCES",
        "",
        "| Feature | Passive attacks | Active attacks |",
        "|---|---|---|",
        "| Main action | Observe or monitor | Interfere or alter |",
        "| Main concern | Confidentiality | Integrity or availability, among other effects |",
        "| Lecture examples | Network analysis, eavesdropping, traffic analysis | Masquerading, message modification, denial of service |",
        "",
        "4. AN IMPORTANT CONNECTION",
        (
            "Your lecture describes packet replay on page 33 "
            "as combining passive and active actions. Data "
            "packets are first captured and then inserted "
            "into a network as another message stream. "
            "This demonstrates that the two categories "
            "can be connected within one incident."
        ),
        "",
        "5. CHECK YOUR UNDERSTANDING",
        (
            "A person secretly monitors network communications. "
            "Would this be passive or active? Explain why."
        ),
        "",
        "SOURCE NOTE",
        (
            "The definitions and comparison are supplementary "
            "teaching explanations. The examples above are "
            "drawn from your uploaded lecture."
        ),
        "",
        "Sources: PAGE 31, PAGE 32, PAGE 33, PAGE 34"
    ])

    return "\n".join(output)


def format_topic_v2(topic, pages):
    """Present more complete topic evidence than V1."""

    output = [
        topic["title"],
        "=" * len(topic["title"]),
        "",
        "What this topic is about:",
        topic["explanation"],
        "",
        "LECTURE CONTENT"
    ]

    selected_pages = []

    for page_number in topic["pages"]:

        content = pages.get(page_number, "")

        if not content:
            continue

        lines = clean_lines(content)

        if not lines:
            continue

        selected_pages.append(str(page_number))

        output.append(f"\nPage {page_number}:")

        for line in lines[:14]:
            output.append("- " + line)

    output.extend([
        "",
        "STUDY GUIDANCE",
        (
            "Review the lecture evidence and identify how "
            "the ideas connect. Ask CEIBA about individual "
            "concepts when you need a more detailed explanation."
        )
    ])

    if selected_pages:
        output.extend([
            "",
            "Sources: " + ", ".join(
                "PAGE " + page
                for page in selected_pages
            )
        ])

    return "\n".join(output)


def teach_access_control_comparison(pages):
    """Compare Mandatory and Discretionary Access Control."""

    mandatory = next(
        item for item in CONCEPT_MAP
        if item["title"] == "Mandatory Access Control"
    )

    discretionary = next(
        item for item in CONCEPT_MAP
        if item["title"] == "Discretionary Access Control"
    )

    output = [
        "CEIBA - CONCEPT COMPARISON",
        "=" * 38,
        "",
        "MANDATORY ACCESS CONTROL (MAC) VS "
        "DISCRETIONARY ACCESS CONTROL (DAC)",
        "",
        "1. MANDATORY ACCESS CONTROL (MAC)",
        mandatory["explanation"],
        "",
        "Lecture evidence:",
    ]

    mandatory_evidence = retrieve_concept_evidence(
        mandatory, pages
    )

    for page_number, lines in mandatory_evidence:
        output.append(f"Page {page_number}:")
        for line in lines[:12]:
            output.append("- " + line)

    output.extend([
        "",
        "2. DISCRETIONARY ACCESS CONTROL (DAC)",
        discretionary["explanation"],
        "",
        "Lecture evidence:",
    ])

    discretionary_evidence = retrieve_concept_evidence(
        discretionary, pages
    )

    for page_number, lines in discretionary_evidence:
        output.append(f"Page {page_number}:")
        for line in lines[:12]:
            output.append("- " + line)

    output.extend([
        "",
        "3. KEY DIFFERENCES",
        "",
        "| Feature | MAC | DAC |",
        "|---|---|---|",
        "| Main authority | Organizational security policy | Resource or information owner |",
        "| Access decision | Enforced according to centrally defined rules | Owner has discretion to grant or restrict access |",
        "| Main basis | Security classifications and policy | Owner-defined permissions |",
        "| Flexibility | Generally more centrally controlled | Generally more flexible for owners |",
        "",
        "4. PRACTICAL UNIVERSITY ILLUSTRATION",
        "",
        "MAC example: A university system applies centrally defined "
        "security classifications. A student's account cannot access "
        "restricted examination records unless the security policy "
        "permits that access.",
        "",
        "DAC example: A lecturer owns a course document and grants "
        "selected students permission to view it. The lecturer can "
        "change those permissions according to the system's rules.",
        "",
        "5. CHECK YOUR UNDERSTANDING",
        "",
        "a) Who determines access under MAC?",
        "b) What authority does an information owner have under DAC?",
        "c) Why is MAC generally more centrally controlled?",
        "d) Give one university example of DAC.",
        "e) Explain one important difference between MAC and DAC.",
        "",
        "SOURCE NOTE",
        "",
        "The lecture evidence is extracted from page 16 of your "
        "uploaded document. The comparison table and university "
        "illustrations are supplementary teaching explanations. "
        "Actual access-control implementations may vary.",
        "",
        "Source: PAGE 16",
    ])

    return "\n".join(output)



def can_handle_question(question):
    """
    Determine whether a question belongs to the
    specialized Information Security teaching engine.

    General academic questions should use document retrieval.
    """

    if not isinstance(question, str) or not question.strip():
        return False

    # Assignment requests must explicitly mention an assignment.
    # Do not classify ordinary phrases such as "personal data"
    # as assignment requests.
    if re.search(r"\bassignments?\b", question, re.IGNORECASE):
        return True

    if detect_whole_unit_request(question):
        return True

    normalized = normalize_text(question)

    comparison_words = {
        "compare",
        "differentiate",
        "difference",
        "distinguish",
        "contrast"
    }

    asks_comparison = bool(
        comparison_words.intersection(normalized.split())
    )

    if asks_comparison:
        words = set(normalized.split())

        if {"passive", "active"}.issubset(words):
            return True

        mentions_mac = (
            "mac" in words
            or {"mandatory", "access", "control"}.issubset(words)
        )

        mentions_dac = (
            "dac" in words
            or {"discretionary", "access", "control"}.issubset(words)
        )

        if mentions_mac and mentions_dac:
            return True

    if identify_concepts(question):
        return True

    if identify_topics(question):
        return True

    return False


def answer_teaching_request(document_text, question):
    """
    Main entry point for CEIBA Teaching Engine V2.

    Priority:
    1. Assignment requests.
    2. Whole-unit requests.
    3. Specific concept requests.
    4. Topic requests.
    """

    if not isinstance(question, str) or not question.strip():
        return "Please enter a question about your uploaded document."

    if not isinstance(document_text, str) or not document_text.strip():
        return "This document does not contain readable extracted text."

    if detect_assignment_request(question):
        return teach_assignment(document_text)

    if detect_whole_unit_request(question):
        return teach_whole_unit(document_text)

    pages = extract_pages(document_text)

    normalized_question = normalize_text(question)

    asks_comparison = any(
        word in normalized_question.split()
        for word in [
            "compare",
            "differentiate",
            "difference",
            "distinguish",
            "contrast"
        ]
    )

    mentions_passive = (
        "passive" in normalized_question.split()
    )

    mentions_active = (
        "active" in normalized_question.split()
    )

    if asks_comparison and mentions_passive and mentions_active:
        return teach_attack_comparison(pages)

    mentions_mac = (
        bool(re.search(r"\bmac\b", normalized_question))
        or (
            "mandatory" in normalized_question.split()
            and "access" in normalized_question.split()
            and "control" in normalized_question.split()
        )
    )

    mentions_dac = (
        bool(re.search(r"\bdac\b", normalized_question))
        or (
            "discretionary" in normalized_question.split()
            and "access" in normalized_question.split()
            and "control" in normalized_question.split()
        )
    )

    if asks_comparison and mentions_mac and mentions_dac:
        return teach_access_control_comparison(pages)

    concepts = identify_concepts(question)

    if concepts:
        return teach_multiple_concepts(concepts, pages)

    topics = identify_topics(question)

    if topics:
        return "\n\n".join(
            format_topic_v2(topic, pages)
            for topic in topics
        )

    return (
        "I couldn't confidently identify the concept or topic "
        "you want to study. Try asking about social engineering, "
        "phishing, cloud data ownership, strategic alignment, "
        "passive attacks, active attacks or another topic "
        "covered in your uploaded lecture."
    )
