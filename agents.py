"""
Agents Module - All Agent Logic
EY Techathon 6.0 - Problem Statement 4
"""

from datetime import datetime
from typing import Dict, List, Tuple
import json

class SalesAgent:
    """Sales Agent - Identifies and qualifies RFPs"""
    
    def __init__(self, db):
        self.db = db
        self.name = "Sales Agent"
    
    def scan_rfps(self) -> List[Dict]:
        """Scan for pending RFPs"""
        print(f"\n🔍 {self.name}: Scanning for RFPs...")
        rfps = self.db.get_all_pending_rfps()
        
        rfp_list = []
        for rfp in rfps:
            rfp_id, title, url, due_date, priority = rfp
            days_left = (datetime.strptime(due_date, "%Y-%m-%d") - datetime.now()).days
            
            rfp_list.append({
                'id': rfp_id,
                'title': title,
                'url': url,
                'due_date': due_date,
                'days_remaining': days_left,
                'priority': priority
            })
        
        print(f"  ✓ Found {len(rfp_list)} pending RFPs")
        return rfp_list
    
    def select_rfp(self, rfp_list: List[Dict]) -> Dict:
        """Select RFP based on priority and deadline"""
        if not rfp_list:
            return None
        
        # Sort by priority (high first) then by days remaining
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        sorted_rfps = sorted(rfp_list, 
                           key=lambda x: (priority_order.get(x['priority'], 3), 
                                        x['days_remaining']))
        
        selected = sorted_rfps[0]
        print(f"  ✓ Selected: {selected['title']}")
        print(f"    Priority: {selected['priority'].upper()}")
        print(f"    Due in: {selected['days_remaining']} days")
        
        return selected
    
    def get_rfp_summary(self, rfp_id: int) -> Dict:
        """Get detailed RFP summary"""
        rfp_details = self.db.get_rfp_details(rfp_id)
        
        summary = {
            'rfp_id': rfp_details['id'],
            'title': rfp_details['title'],
            'due_date': rfp_details['due_date'],
            'requirements': [],
            'tests': rfp_details['tests']
        }
        
        for req in rfp_details['requirements']:
            summary['requirements'].append({
                'item': req[2],  # item_name
                'quantity': req[3],
                'specs': {
                    'voltage': req[4],
                    'material': req[5],
                    'diameter': req[6],
                    'standard': req[7]
                }
            })
        
        return summary

class TechnicalAgent:
    """Technical Agent - Matches products to RFP specifications"""
    
    def __init__(self, db):
        self.db = db
        self.name = "Technical Agent"
    
    def match_specifications(self, required_specs: Dict) -> List[Dict]:
        """Match products to required specifications"""
        print(f"\n🔧 {self.name}: Matching product specifications...")
        
        all_products = self.db.get_all_products()
        matches = []
        
        for product in all_products:
            sku, name, voltage, material, diameter, weight, standard, insulation, price, created_at = product
            
            # Calculate match score
            match_score = 0
            total_criteria = 0
            comparison = {}
            
            # Voltage match
            if required_specs.get('voltage'):
                total_criteria += 1
                if voltage == required_specs['voltage']:
                    match_score += 1
                    comparison['voltage'] = '✅'
                else:
                    comparison['voltage'] = '❌'
            
            # Material match
            if required_specs.get('material'):
                total_criteria += 1
                if material == required_specs['material']:
                    match_score += 1
                    comparison['material'] = '✅'
                else:
                    comparison['material'] = '❌'
            
            # Diameter match
            if required_specs.get('diameter'):
                total_criteria += 1
                if diameter == required_specs['diameter']:
                    match_score += 1
                    comparison['diameter'] = '✅'
                else:
                    comparison['diameter'] = '❌'
            
            # Standard match (optional)
            if required_specs.get('standard'):
                total_criteria += 1
                if standard == required_specs['standard']:
                    match_score += 1
                    comparison['standard'] = '✅'
                else:
                    comparison['standard'] = '❌'
            
            # Calculate match percentage
            match_percent = (match_score / total_criteria * 100) if total_criteria > 0 else 0
            
            matches.append({
                'sku': sku,
                'name': name,
                'match_percent': round(match_percent, 1),
                'price': price,
                'specs': {
                    'voltage': voltage,
                    'material': material,
                    'diameter': diameter,
                    'standard': standard,
                    'insulation': insulation
                },
                'comparison': comparison
            })
        
        # Sort by match percentage
        matches.sort(key=lambda x: x['match_percent'], reverse=True)
        
        print(f"  ✓ Analyzed {len(matches)} products")
        print(f"  ✓ Top match: {matches[0]['sku']} ({matches[0]['match_percent']}%)")
        
        return matches
    
    def get_top_recommendations(self, matches: List[Dict], top_n: int = 3) -> List[Dict]:
        """Get top N product recommendations"""
        return matches[:top_n]
    
    def select_best_match(self, matches: List[Dict]) -> Dict:
        """Select the best matching product"""
        if not matches:
            return None
        return matches[0]

class PricingAgent:
    """Pricing Agent - Calculates costs"""
    
    def __init__(self, db):
        self.db = db
        self.name = "Pricing Agent"
    
    def calculate_costs(self, sku: str, quantity: int, tests: List[str]) -> Dict:
        """Calculate total costs including materials and tests"""
        print(f"\n💰 {self.name}: Calculating costs...")
        
        # Get product price
        all_products = self.db.get_all_products()
        product_price = 0.0
        product_name = ""

        for product in all_products:
            if product[0] == sku:
                product_price = float(
                    str(product[8]).replace("₹", "").strip()
                )
                product_name = product[1]
                break

        # Ensure quantity is numeric
        quantity = float(quantity)

        # Calculate material cost
        material_cost = product_price * quantity

        
        # Calculate test costs
        test_costs = {}
        total_test_cost = 0
        
        for test in tests:
            cost = self.db.get_test_cost(test)
            test_costs[test] = cost
            total_test_cost += cost
        
        # Total cost
        total_cost = material_cost + total_test_cost
        
        pricing_breakdown = {
            'sku': sku,
            'product_name': product_name,
            'unit_price': product_price,
            'quantity': quantity,
            'material_cost': material_cost,
            'test_costs': test_costs,
            'total_test_cost': total_test_cost,
            'grand_total': total_cost
        }
        
        print(f"  ✓ Material cost: ₹{material_cost:,}")
        print(f"  ✓ Test cost: ₹{total_test_cost:,}")
        print(f"  ✓ Grand total: ₹{total_cost:,}")
        
        return pricing_breakdown

class MasterAgent:
    """Master Agent - Orchestrates all agents and consolidates responses"""
    
    def __init__(self, db):
        self.db = db
        self.sales_agent = SalesAgent(db)
        self.technical_agent = TechnicalAgent(db)
        self.pricing_agent = PricingAgent(db)
        self.name = "Master Agent"
    
    def execute_workflow(self) -> Dict:
        """Execute the complete RFP response workflow"""
        print("\n" + "="*70)
        print(f"🎯 {self.name}: Starting RFP Response Workflow")
        print("="*70)
        
        # Step 1: Sales Agent identifies RFPs
        rfp_list = self.sales_agent.scan_rfps()
        
        if not rfp_list:
            print("\n❌ No pending RFPs found")
            return None
        
        # Select best RFP
        selected_rfp = self.sales_agent.select_rfp(rfp_list)
        
        # Get detailed RFP summary
        rfp_summary = self.sales_agent.get_rfp_summary(selected_rfp['id'])
        
        # Step 2: Technical Agent matches products
        if not rfp_summary['requirements']:
            print("\n❌ No requirements found in RFP")
            return None
        
        # Get first requirement (in real scenario, process all)
        requirement = rfp_summary['requirements'][0]
        
        # Match products
        matches = self.technical_agent.match_specifications(requirement['specs'])
        top_3 = self.technical_agent.get_top_recommendations(matches, 3)
        best_match = self.technical_agent.select_best_match(matches)
        
        # Step 3: Pricing Agent calculates costs
        pricing = self.pricing_agent.calculate_costs(
            best_match['sku'],
            requirement['quantity'],
            rfp_summary['tests']
        )
        
        # Step 4: Consolidate final response
        final_response = self.consolidate_response(
            rfp_summary, 
            best_match, 
            top_3, 
            pricing
        )
        
        # Save to database
        self.save_response(rfp_summary['rfp_id'], best_match, pricing, final_response)
        
        # Update RFP status
        self.db.update_rfp_status(rfp_summary['rfp_id'], 'processed')
        
        print("\n" + "="*70)
        print("✅ Workflow Completed Successfully")
        print("="*70)
        
        return final_response
    
    def consolidate_response(self, rfp_summary: Dict, best_match: Dict, 
                           top_3: List[Dict], pricing: Dict) -> Dict:
        """Consolidate all agent outputs into final response"""
        print(f"\n📋 {self.name}: Consolidating final response...")
        
        response = {
            'rfp_details': {
                'id': rfp_summary['rfp_id'],
                'title': rfp_summary['title'],
                'due_date': rfp_summary['due_date']
            },
            'technical_recommendation': {
                'recommended_sku': best_match['sku'],
                'product_name': best_match['name'],
                'spec_match_percent': best_match['match_percent'],
                'top_3_alternatives': [
                    {
                        'sku': m['sku'],
                        'name': m['name'],
                        'match_percent': m['match_percent']
                    } for m in top_3
                ],
                'specification_comparison': best_match['comparison']
            },
            'pricing_summary': pricing,
            'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        print("  ✓ Final response consolidated")
        
        return response
    
    def save_response(self, rfp_id: int, best_match: Dict, pricing: Dict, response: Dict):
        """Save response to database"""
        response_text = json.dumps(response, indent=2)
        self.db.save_rfp_response(
            rfp_id,
            best_match['sku'],
            best_match['match_percent'],
            pricing['grand_total'],
            response_text
        )
        print("  ✓ Response saved to database")

# Test the agents
if __name__ == "__main__":
    from database import RFPDatabase
    
    db = RFPDatabase()
    master = MasterAgent(db)
    result = master.execute_workflow()
    
    if result:
        print("\n📄 Final Response Summary:")
        print(json.dumps(result, indent=2))
    
    db.close()