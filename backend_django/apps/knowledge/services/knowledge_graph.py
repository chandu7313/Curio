"""
Curio Knowledge Vault — Adaptive Learning Intelligence & Knowledge Connections Engine
Semantic relationship mapper, prerequisite chainer, and concept categorizer.
"""
import re
from typing import Dict, List, Optional, Any, Set

VALID_RELATIONSHIPS = [
    'prerequisite',
    'related',
    'advanced',
    'alternative',
    'confused_with',
    'used_with',
    'subconcept',
    'paradigm',
]

def normalize_relation_type(rel: str) -> str:
    """Normalize relationship types to the canonical set."""
    lower = (rel or '').lower().strip()
    if lower in ('used_with', 'paradigm'):
        return 'related'
    if lower == 'subconcept':
        return 'advanced'
    if lower in ('prerequisite', 'related', 'advanced', 'alternative', 'confused_with'):
        return lower
    return 'related'

def normalize_key(text: str) -> str:
    """Normalize search strings for knowledge graph indexing."""
    if not text:
        return ''
    cleaned = re.sub(r'[^\w\s]', '', text.lower())
    return re.sub(r'\s+', ' ', cleaned).strip()

KNOWLEDGE_GRAPH: Dict[str, List[Dict[str, str]]] = {
    # Python ecosystem — Iterables, Iterators, Generators, Functional
    'iterable': [
        {'term': 'Iterators', 'relation': 'advanced', 'label': 'Object that produces elements via __next__'},
        {'term': 'Generators', 'relation': 'advanced', 'label': 'Functions that yield lazy iterable sequences'},
        {'term': 'Lazy evaluation', 'relation': 'related', 'label': 'Deferred computation pattern'},
        {'term': 'for loops', 'relation': 'related', 'label': 'Core imperative iteration mechanism'},
        {'term': 'Iterators', 'relation': 'confused_with', 'label': 'Iterables produce iterators; iterators maintain state'},
    ],
    'iterables': [
        {'term': 'Iterators', 'relation': 'advanced', 'label': 'Object that produces elements via __next__'},
        {'term': 'Generators', 'relation': 'advanced', 'label': 'Functions that yield lazy iterable sequences'},
        {'term': 'Lazy evaluation', 'relation': 'related', 'label': 'Deferred computation pattern'},
        {'term': 'for loops', 'relation': 'related', 'label': 'Core imperative iteration mechanism'},
        {'term': 'Iterators', 'relation': 'confused_with', 'label': 'Iterables produce iterators; iterators maintain state'},
    ],
    'python iterable': [
        {'term': 'Iterators', 'relation': 'advanced', 'label': 'Object that produces elements via __next__'},
        {'term': 'Generators', 'relation': 'advanced', 'label': 'Functions that yield lazy iterable sequences'},
        {'term': 'Lazy evaluation', 'relation': 'related', 'label': 'Deferred computation pattern'},
        {'term': 'for loops', 'relation': 'related', 'label': 'Core imperative iteration mechanism'},
    ],
    'python iterables': [
        {'term': 'Iterators', 'relation': 'advanced', 'label': 'Object that produces elements via __next__'},
        {'term': 'Generators', 'relation': 'advanced', 'label': 'Functions that yield lazy iterable sequences'},
        {'term': 'Lazy evaluation', 'relation': 'related', 'label': 'Deferred computation pattern'},
        {'term': 'for loops', 'relation': 'related', 'label': 'Core imperative iteration mechanism'},
    ],
    'iterator': [
        {'term': 'Iterables', 'relation': 'prerequisite', 'label': 'Must understand collection before stateful traversal'},
        {'term': 'Generators', 'relation': 'advanced', 'label': 'Syntactic sugar for writing iterators easily'},
        {'term': 'next() & StopIteration', 'relation': 'related', 'label': 'Low-level iteration protocol primitives'},
        {'term': 'Iterables', 'relation': 'confused_with', 'label': 'Iterables can be re-iterated; iterators are exhausted'},
    ],
    'iterators': [
        {'term': 'Iterables', 'relation': 'prerequisite', 'label': 'Must understand collection before stateful traversal'},
        {'term': 'Generators', 'relation': 'advanced', 'label': 'Syntactic sugar for writing iterators easily'},
        {'term': 'next() & StopIteration', 'relation': 'related', 'label': 'Low-level iteration protocol primitives'},
        {'term': 'Iterables', 'relation': 'confused_with', 'label': 'Iterables can be re-iterated; iterators are exhausted'},
    ],
    'generator': [
        {'term': 'Iterators', 'relation': 'prerequisite', 'label': 'Generators are a special type of iterator'},
        {'term': 'yield statement', 'relation': 'related', 'label': 'Pauses function execution and returns value'},
        {'term': 'Lazy evaluation', 'relation': 'related', 'label': 'Memory-efficient on-demand streaming'},
        {'term': 'Generator expressions', 'relation': 'alternative', 'label': 'Inline comprehension-like generator syntax'},
        {'term': 'Coroutines', 'relation': 'advanced', 'label': 'Bi-directional generator communication'},
    ],
    'generators': [
        {'term': 'Iterators', 'relation': 'prerequisite', 'label': 'Generators are a special type of iterator'},
        {'term': 'yield statement', 'relation': 'related', 'label': 'Pauses function execution and returns value'},
        {'term': 'Lazy evaluation', 'relation': 'related', 'label': 'Memory-efficient on-demand streaming'},
        {'term': 'Generator expressions', 'relation': 'alternative', 'label': 'Inline comprehension-like generator syntax'},
        {'term': 'Coroutines', 'relation': 'advanced', 'label': 'Bi-directional generator communication'},
    ],
    'lazy evaluation': [
        {'term': 'Iterators', 'relation': 'prerequisite', 'label': 'Stateful protocol powering lazy streams'},
        {'term': 'Generators', 'relation': 'related', 'label': 'Primary Python implementation of laziness'},
        {'term': 'Memory optimization', 'relation': 'related', 'label': 'Avoids allocating massive arrays in RAM'},
        {'term': 'Eager evaluation', 'relation': 'alternative', 'label': 'Immediate computation of entire result'},
    ],
    'map': [
        {'term': 'Iterables', 'relation': 'prerequisite', 'label': 'Operates over iterables'},
        {'term': 'Lambda functions', 'relation': 'used_with', 'label': 'Frequently paired with lambdas'},
        {'term': 'List comprehensions', 'relation': 'alternative', 'label': 'Pythonic alternative'},
        {'term': 'Functional programming', 'relation': 'paradigm', 'label': 'Foundational paradigm'},
    ],
    'python map': [
        {'term': 'Iterables', 'relation': 'prerequisite', 'label': 'Operates over iterables'},
        {'term': 'Lambda functions', 'relation': 'used_with', 'label': 'Frequently paired with lambdas'},
        {'term': 'List comprehensions', 'relation': 'alternative', 'label': 'Pythonic alternative'},
        {'term': 'Functional programming', 'relation': 'paradigm', 'label': 'Foundational paradigm'},
    ],
    'filter': [
        {'term': 'Iterables', 'relation': 'prerequisite', 'label': 'Filters elements from an iterable collection'},
        {'term': 'Lambda functions', 'relation': 'related', 'label': 'Predicate functions passed to filter'},
        {'term': 'List comprehensions', 'relation': 'alternative', 'label': '[x for x in list if cond] alternative'},
        {'term': 'Python map', 'relation': 'confused_with', 'label': 'map transforms each item; filter selects subset'},
    ],
    'list comprehension': [
        {'term': 'Generator expressions', 'relation': 'alternative', 'label': 'Memory-efficient lazy streaming'},
        {'term': 'for loops', 'relation': 'prerequisite', 'label': 'Imperative foundation'},
        {'term': 'Python map()', 'relation': 'alternative', 'label': 'Functional counterpart'},
    ],
    'lambda': [
        {'term': 'Anonymous functions', 'relation': 'subconcept', 'label': 'Theoretical basis'},
        {'term': 'Higher-order functions', 'relation': 'used_with', 'label': 'Primary use context'},
        {'term': 'Closures', 'relation': 'used_with', 'label': 'Captures enclosing state'},
    ],
    'lambda functions': [
        {'term': 'Higher-order functions', 'relation': 'prerequisite', 'label': 'Functions passed into or returned from functions'},
        {'term': 'Python map()', 'relation': 'related', 'label': 'Common transformation consumer'},
        {'term': 'def functions', 'relation': 'alternative', 'label': 'Standard named multiline functions'},
        {'term': 'Closures', 'relation': 'related', 'label': 'Capturing enclosing lexical scope'},
    ],
    'decorator': [
        {'term': 'Closures', 'relation': 'prerequisite', 'label': 'Inner wrapper functions capturing outer scope'},
        {'term': 'Higher-order functions', 'relation': 'prerequisite', 'label': 'Functions taking and returning functions'},
        {'term': 'functools.wraps', 'relation': 'related', 'label': 'Preserves docstrings and metadata'},
        {'term': 'Class decorators', 'relation': 'advanced', 'label': 'Decorating class constructors and methods'},
        {'term': 'Monkey patching', 'relation': 'alternative', 'label': 'Brittle runtime attribute replacement'},
    ],
    'decorators': [
        {'term': 'Closures', 'relation': 'prerequisite', 'label': 'Inner wrapper functions capturing outer scope'},
        {'term': 'Higher-order functions', 'relation': 'prerequisite', 'label': 'Functions taking and returning functions'},
        {'term': 'functools.wraps', 'relation': 'related', 'label': 'Preserves docstrings and metadata'},
        {'term': 'Class decorators', 'relation': 'advanced', 'label': 'Decorating class constructors and methods'},
        {'term': 'Monkey patching', 'relation': 'alternative', 'label': 'Brittle runtime attribute replacement'},
    ],

    # JavaScript & React Ecosystem
    'memoization': [
        {'term': 'Pure functions', 'relation': 'prerequisite', 'label': 'Required for safe caching'},
        {'term': 'Cache invalidation', 'relation': 'used_with', 'label': 'Critical lifecycle concern'},
        {'term': 'Space-time tradeoff', 'relation': 'paradigm', 'label': 'Algorithmic principle'},
        {'term': 'React useMemo', 'relation': 'subconcept', 'label': 'React implementation'},
    ],
    'usememo': [
        {'term': 'Referential equality', 'relation': 'prerequisite', 'label': 'Prevents unnecessary re-renders'},
        {'term': 'useCallback', 'relation': 'used_with', 'label': 'Function memoization sibling'},
        {'term': 'React.memo', 'relation': 'used_with', 'label': 'Component-level memoization'},
        {'term': 'Fiber reconciliation', 'relation': 'subconcept', 'label': 'Underlying React mechanism'},
    ],
    'usecallback': [
        {'term': 'useMemo', 'relation': 'alternative', 'label': 'useMemo(() => fn, deps) sugar'},
        {'term': 'Closures', 'relation': 'prerequisite', 'label': 'Captures lexical dependencies'},
        {'term': 'React.memo', 'relation': 'used_with', 'label': 'Optimizes child component renders'},
    ],
    'closure': [
        {'term': 'Lexical scoping', 'relation': 'prerequisite', 'label': 'Determines variable availability'},
        {'term': 'Heap allocation', 'relation': 'subconcept', 'label': 'Engine memory behavior'},
        {'term': 'Higher-order functions', 'relation': 'used_with', 'label': 'Factory & wrapper patterns'},
        {'term': 'Garbage collection', 'relation': 'subconcept', 'label': 'Retained memory implications'},
    ],
    'async await': [
        {'term': 'Promises', 'relation': 'prerequisite', 'label': 'Underlying primitive'},
        {'term': 'Event loop', 'relation': 'prerequisite', 'label': 'Async execution engine'},
        {'term': 'Microtask queue', 'relation': 'subconcept', 'label': 'V8 priority queue'},
        {'term': 'Promise.all', 'relation': 'used_with', 'label': 'Concurrent resolution'},
    ],
    'promise': [
        {'term': 'Event loop', 'relation': 'prerequisite', 'label': 'Runtime task runner'},
        {'term': 'Callbacks', 'relation': 'alternative', 'label': 'Legacy asynchronous pattern'},
        {'term': 'async await', 'relation': 'used_with', 'label': 'Modern synchronous-like syntax'},
    ],
    'shadow dom': [
        {'term': 'Web components', 'relation': 'paradigm', 'label': 'Component architecture'},
        {'term': 'AdoptedStyleSheets', 'relation': 'used_with', 'label': 'Shared styling construct'},
        {'term': 'Event retargeting', 'relation': 'subconcept', 'label': 'Cross-boundary event security'},
        {'term': 'Custom elements', 'relation': 'used_with', 'label': 'DOM tag encapsulation'},
    ],
    'content security policy': [
        {'term': 'XSS prevention', 'relation': 'paradigm', 'label': 'Primary security purpose'},
        {'term': 'CORS', 'relation': 'used_with', 'label': 'Resource access restrictions'},
        {'term': 'script-src', 'relation': 'subconcept', 'label': 'Key execution directive'},
        {'term': 'Nonce / Hash', 'relation': 'used_with', 'label': 'Inline script verification'},
    ],
    'csp': [
        {'term': 'XSS prevention', 'relation': 'paradigm', 'label': 'Primary security purpose'},
        {'term': 'CORS', 'relation': 'used_with', 'label': 'Resource access restrictions'},
        {'term': 'script-src', 'relation': 'subconcept', 'label': 'Key execution directive'},
    ],

    # Distributed Systems & Architecture
    'cap theorem': [
        {'term': 'Distributed consensus', 'relation': 'prerequisite', 'label': 'Network coordination'},
        {'term': 'PACELC theorem', 'relation': 'alternative', 'label': 'Extended latency tradeoff'},
        {'term': 'Eventual consistency', 'relation': 'used_with', 'label': 'AP database model'},
        {'term': 'Partition tolerance', 'relation': 'subconcept', 'label': 'Non-negotiable on networks'},
    ],
    'idempotency': [
        {'term': 'HTTP PUT/DELETE', 'relation': 'used_with', 'label': 'REST protocol guarantees'},
        {'term': 'Retry mechanisms', 'relation': 'prerequisite', 'label': 'Safe network re-transmission'},
        {'term': 'Message queues', 'relation': 'used_with', 'label': 'At-least-once delivery handling'},
    ],
}

def generate_dynamic_relations(term: str, category: str = '') -> List[Dict[str, str]]:
    """Dynamic relationship inferrer based on common patterns."""
    lower = term.lower()

    if any(k in lower for k in ('hook', 'state', 'effect')):
        return [
            {'term': 'Component lifecycle', 'relation': 'prerequisite', 'label': 'Re-render triggers'},
            {'term': 'Immutability', 'relation': 'related', 'label': 'State update rule'},
            {'term': 'Fiber tree', 'relation': 'advanced', 'label': 'React internal graph'},
        ]

    if any(k in lower for k in ('api', 'http', 'rest')):
        return [
            {'term': 'HTTP status codes', 'relation': 'prerequisite', 'label': 'Standard response protocol'},
            {'term': 'Idempotency', 'relation': 'related', 'label': 'Safe network retries'},
            {'term': 'GraphQL', 'relation': 'alternative', 'label': 'Declarative query alternative'},
        ]

    if any(k in lower for k in ('sort', 'search', 'tree', 'graph')):
        return [
            {'term': 'Big-O notation', 'relation': 'prerequisite', 'label': 'Complexity evaluation'},
            {'term': 'Recursion', 'relation': 'related', 'label': 'Traversal mechanics'},
            {'term': 'Memory overhead', 'relation': 'advanced', 'label': 'Stack vs heap trade-off'},
        ]

    return [
        {'term': 'Architecture trade-offs', 'relation': 'related', 'label': 'Design considerations'},
        {'term': 'Best practices', 'relation': 'related', 'label': 'Industry conventions'},
        {'term': 'Edge cases', 'relation': 'advanced', 'label': 'Reliability bounds'},
    ]

def get_related_concepts(concept_term: str, context_category: str = '') -> List[Dict[str, str]]:
    """Retrieve meaningful connected concepts for a given concept term."""
    if not concept_term:
        return []

    raw_key = normalize_key(concept_term)

    # Exact match
    if raw_key in KNOWLEDGE_GRAPH:
        return KNOWLEDGE_GRAPH[raw_key]

    # Partial match
    for key, relations in KNOWLEDGE_GRAPH.items():
        if raw_key in key or key in raw_key:
            return relations

    return generate_dynamic_relations(concept_term, context_category)

def infer_concept_category(term: str, language: Optional[str] = None) -> str:
    """Categorize a concept into a broad domain automatically."""
    lower = (term or '').lower()
    lang = (language or '').lower()

    if (
        lang == 'python' or
        any(k in lower for k in ('python', 'django', 'flask', 'iterable', 'yield', 'lambda'))
    ):
        return 'Python'

    if lower.startswith('use') or 'react' in lower or 'jsx' in lower:
        return 'React'

    if (
        lang in ('javascript', 'typescript') or
        re.search(r'\bjs\b', lower) or
        any(k in lower for k in ('javascript', 'node', 'closure', 'promise'))
    ):
        return 'JavaScript'

    if (
        re.search(r'\bcap\b', lower) or
        any(k in lower for k in ('microservice', 'distributed', 'cache', 'concurrency', 'idempotenc', 'consensus'))
    ):
        return 'Architecture'

    if any(k in lower for k in ('sort', 'search', 'tree', 'graph', 'big-o', 'complexity')):
        return 'Algorithms'

    if any(k in lower for k in ('auth', 'jwt', 'csp', 'xss', 'csrf', 'cipher', 'security', 'nonce', 'sanitize')):
        return 'Security'

    if (
        re.search(r'\bdom\b', lower) or
        re.search(r'\bcss\b', lower) or
        re.search(r'\bhtml\b', lower) or
        'web component' in lower
    ):
        return 'Web Standards'

    return 'General'

def validate_relationship(source_term: str, target_term: str, relation: str, label: str = '') -> Dict[str, Any]:
    """Validate a concept relationship before adding it to the graph."""
    if not source_term or not source_term.strip():
        return {'valid': False, 'error': 'Source term cannot be empty'}
    if not target_term or not target_term.strip():
        return {'valid': False, 'error': 'Target term cannot be empty'}

    s = normalize_key(source_term)
    t = normalize_key(target_term)

    if s == t:
        return {'valid': False, 'error': 'Self-referential relationships are not permitted'}

    rel_lower = (relation or '').lower().strip()
    if rel_lower not in VALID_RELATIONSHIPS:
        return {
            'valid': False,
            'error': f'Invalid relationship type "{relation}". Allowed: prerequisite, related, advanced, alternative, confused_with.',
        }

    return {'valid': True}

def get_curated_recommendations(concept_term: str, user_concepts: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """Generate 3-4 curated recommendations for next steps after exploring a concept."""
    if not concept_term:
        return []
    related = get_related_concepts(concept_term)
    if not related:
        return []

    user_concepts = user_concepts or []
    user_terms: Set[str] = {
        normalize_key(c.get('selectedText') or c.get('term') or c.get('title') or '')
        for c in user_concepts
    }

    recommendations: List[Dict[str, Any]] = []

    for rel in related:
        if len(recommendations) >= 4:
            break

        norm_rel_term = normalize_key(rel['term'])
        already_understood = any(
            normalize_key(c.get('selectedText') or c.get('term') or '') == norm_rel_term and
            c.get('understandingLevel') == 'understood'
            for c in user_concepts
        )

        if already_understood and rel['relation'] == 'prerequisite':
            continue

        rel_canonical = normalize_relation_type(rel['relation'])
        if rel_canonical == 'prerequisite':
            action = f"Learn {rel['term']} (Prerequisite)"
        elif rel_canonical == 'advanced':
            action = f"Understand {rel['term']}"
        elif rel_canonical == 'alternative':
            action = f"Compare with {rel['term']}"
        elif rel_canonical == 'confused_with':
            action = f"Clarify difference with {rel['term']}"
        else:
            action = f"Explore {rel['term']}"

        recommendations.append({
            'term': rel['term'],
            'action': action,
            'reason': rel.get('label') or f"Connected via {rel_canonical} relationship",
            'relation': rel_canonical,
            'isSaved': norm_rel_term in user_terms,
        })

    return recommendations[:4]
