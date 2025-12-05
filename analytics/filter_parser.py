"""
Dynamic filter parser for multi-table filtering.
Supports: and, or, not, eq operators
"""
from django.db.models import Q
from typing import Any, Dict, List


class FilterParser:
    """Parses dynamic filter JSON into Django Q objects"""
    
    @staticmethod
    def parse(filter_data: Dict[str, Any]) -> Q:
        """
        Parse filter dictionary into Django Q object
        
        Example:
        {
            "and": [
                {"eq": {"user__country__name": "USA"}},
                {"or": [
                    {"eq": {"blog__created_at__gte": "2024-01-01"}},
                    {"eq": {"blog__created_at__lte": "2024-12-31"}}
                ]}
            ]
        }
        """
        if not filter_data:
            return Q()
        
        return FilterParser._parse_node(filter_data)
    
    @staticmethod
    def _parse_node(node: Any) -> Q:
        """Recursively parse a filter node"""
        if not isinstance(node, dict):
            return Q()
        
        # Handle 'and' operator
        if 'and' in node:
            conditions = node['and']
            if not isinstance(conditions, list):
                return Q()
            q_objects = [FilterParser._parse_node(cond) for cond in conditions]
            result = Q()
            for q_obj in q_objects:
                result &= q_obj
            return result
        
        # Handle 'or' operator
        if 'or' in node:
            conditions = node['or']
            if not isinstance(conditions, list):
                return Q()
            q_objects = [FilterParser._parse_node(cond) for cond in conditions]
            result = Q()
            for q_obj in q_objects:
                result |= q_obj
            return result
        
        # Handle 'not' operator
        if 'not' in node:
            condition = node['not']
            return ~FilterParser._parse_node(condition)
        
        # Handle 'eq' operator
        if 'eq' in node:
            eq_data = node['eq']
            if not isinstance(eq_data, dict):
                return Q()
            result = Q()
            for field, value in eq_data.items():
                result &= Q(**{field: value})
            return result
        
        # If it's a direct field-value pair (shorthand)
        if len(node) == 1:
            field, value = next(iter(node.items()))
            return Q(**{field: value})
        
        return Q()


