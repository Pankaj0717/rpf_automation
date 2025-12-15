"""
Database Module - SQLite Database Setup and Operations
EY Techathon 6.0 - Problem Statement 4
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import os
from typing import List, Dict, Tuple, Optional

class RFPDatabase:
    """Manages all database operations for the RFP system"""
    
    def __init__(self, db_name: str = "rfp_system.db"):
        """Initialize database connection and create tables"""
        self.db_name = db_name
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.populate_sample_data()
        print(f"✅ Database initialized: {db_name}")
    
    def create_tables(self):
        """Create all required tables if they don't exist"""
        
        # Products table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                sku TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                voltage TEXT,
                conductor_material TEXT,
                diameter TEXT,
                weight_per_km TEXT,
                standard TEXT,
                insulation TEXT,
                unit_price REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Test pricing table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_pricing (
                test_name TEXT PRIMARY KEY,
                cost REAL NOT NULL,
                description TEXT,
                duration_hours INTEGER
            )
        """)
        
        # RFPs table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS rfps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                url TEXT,
                due_date TEXT,
                status TEXT DEFAULT 'pending',
                priority TEXT DEFAULT 'medium',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_at TIMESTAMP
            )
        """)
        
        # RFP requirements table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS rfp_requirements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfp_id INTEGER,
                item_name TEXT,
                quantity INTEGER,
                voltage TEXT,
                conductor_material TEXT,
                diameter TEXT,
                standard TEXT,
                additional_specs TEXT,
                FOREIGN KEY (rfp_id) REFERENCES rfps(id) ON DELETE CASCADE
            )
        """)
        
        # RFP tests table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS rfp_tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfp_id INTEGER,
                test_name TEXT,
                FOREIGN KEY (rfp_id) REFERENCES rfps(id) ON DELETE CASCADE
            )
        """)
        
        # RFP responses table (to store generated responses)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS rfp_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfp_id INTEGER,
                recommended_sku TEXT,
                spec_match_percentage REAL,
                total_cost REAL,
                response_text TEXT,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (rfp_id) REFERENCES rfps(id) ON DELETE CASCADE
            )
        """)
        
        self.conn.commit()
        print("✅ Database tables created")
    
    def populate_sample_data(self):
        """Populate database with sample data"""
        
        # Check if data already exists
        self.cursor.execute("SELECT COUNT(*) FROM products")
        if self.cursor.fetchone()[0] > 0:
            print("📊 Sample data already exists")
            return
        
        print("📝 Populating sample data...")
        
        # Sample products
        products = [
            ("WIRE-001", "1100V Copper Power Cable 6mm", "1100V", "Copper", "6mm", "2.1kg", "IS-694", "PVC", 120),
            ("WIRE-002", "1100V Copper Power Cable 8mm", "1100V", "Copper", "8mm", "3.5kg", "IS-694", "PVC", 180),
            ("WIRE-003", "1100V Aluminum Power Cable 8mm", "1100V", "Aluminum", "8mm", "2.8kg", "IS-1554", "XLPE", 150),
            ("WIRE-004", "1100V Copper Cable 10mm", "1100V", "Copper", "10mm", "4.5kg", "IS-694", "PVC", 220),
            ("CABLE-101", "3.3kV Copper Control Cable", "3.3kV", "Copper", "10mm", "4.2kg", "IS-1554", "XLPE", 250),
            ("CABLE-102", "3.3kV Aluminum Control Cable", "3.3kV", "Aluminum", "10mm", "3.8kg", "IS-1554", "XLPE", 210),
            ("CABLE-201", "11kV XLPE Power Cable", "11kV", "Copper", "16mm", "6.5kg", "IS-7098", "XLPE", 350),
            ("WIRE-005", "415V Flexible Cable", "415V", "Copper", "4mm", "1.5kg", "IS-694", "PVC", 95),
        ]
        
        self.cursor.executemany("""
            INSERT INTO products (sku, product_name, voltage, conductor_material, diameter, 
                                weight_per_km, standard, insulation, unit_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, products)
        
        # Sample test pricing
        tests = [
            ("HV Test", 150, "High Voltage Test", 2),
            ("IR Test", 50, "Insulation Resistance Test", 1),
            ("Acceptance Test", 80, "Site Acceptance Test", 3),
            ("Temperature Rise Test", 100, "Temperature Rise Test", 4),
            ("Short Circuit Test", 200, "Short Circuit Withstand Test", 5),
            ("Partial Discharge Test", 180, "PD Test for Cables", 3),
            ("Mechanical Test", 120, "Mechanical Strength Test", 2),
        ]
        
        self.cursor.executemany("""
            INSERT INTO test_pricing (test_name, cost, description, duration_hours)
            VALUES (?, ?, ?, ?)
        """, tests)
        
        # Sample RFPs
        rfps = [
            ("Supply of 1100V Power Cables for Metro Project", 
             "https://example-psu.gov.in/rfp/2024/RFP-001",
             (datetime.now() + timedelta(days=45)).strftime("%Y-%m-%d"),
             "pending", "high"),
            ("Cable Supply for Smart City Infrastructure",
             "https://example-lstk.com/tenders/RFP-2024-234",
             (datetime.now() + timedelta(days=80)).strftime("%Y-%m-%d"),
             "pending", "medium"),
            ("11kV Cable for Substation Project",
             "https://example-govt.in/rfp/2024/RFP-567",
             (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
             "pending", "high"),
        ]
        
        for rfp in rfps:
            self.cursor.execute("""
                INSERT INTO rfps (title, url, due_date, status, priority)
                VALUES (?, ?, ?, ?, ?)
            """, rfp)
        
        # RFP Requirements
        requirements = [
            (1, "1100V Copper Power Cable", 500, "1100V", "Copper", "8mm", "IS-694", None),
            (2, "3.3kV Control Cable", 300, "3.3kV", "Copper", "10mm", "IS-1554", "XLPE insulation required"),
            (3, "11kV XLPE Power Cable", 200, "11kV", "Copper", "16mm", "IS-7098", "Armoured cable"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO rfp_requirements (rfp_id, item_name, quantity, voltage, 
                                        conductor_material, diameter, standard, additional_specs)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, requirements)
        
        # RFP Tests
        rfp_tests = [
            (1, "HV Test"), (1, "IR Test"), (1, "Acceptance Test"),
            (2, "Temperature Rise Test"), (2, "Short Circuit Test"), (2, "Acceptance Test"),
            (3, "HV Test"), (3, "Partial Discharge Test"), (3, "Mechanical Test"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO rfp_tests (rfp_id, test_name)
            VALUES (?, ?)
        """, rfp_tests)
        
        self.conn.commit()
        print("✅ Sample data populated successfully")
    
    def get_all_pending_rfps(self) -> List[Tuple]:
        """Get all pending RFPs ordered by due date"""
        self.cursor.execute("""
            SELECT id, title, url, due_date, priority
            FROM rfps 
            WHERE status = 'pending'
            ORDER BY due_date
        """)
        return self.cursor.fetchall()
    
    def get_rfp_details(self, rfp_id: int) -> Dict:
        """Get complete details of a specific RFP"""
        # Get RFP basic info
        self.cursor.execute("SELECT * FROM rfps WHERE id = ?", (rfp_id,))
        rfp = self.cursor.fetchone()
        
        if not rfp:
            return None
        
        # Get requirements
        self.cursor.execute("SELECT * FROM rfp_requirements WHERE rfp_id = ?", (rfp_id,))
        requirements = self.cursor.fetchall()
        
        # Get tests
        self.cursor.execute("SELECT test_name FROM rfp_tests WHERE rfp_id = ?", (rfp_id,))
        tests = [row[0] for row in self.cursor.fetchall()]
        
        return {
            "id": rfp[0],
            "title": rfp[1],
            "url": rfp[2],
            "due_date": rfp[3],
            "status": rfp[4],
            "priority": rfp[5],
            "requirements": requirements,
            "tests": tests
        }
    
    def get_all_products(self) -> List[Tuple]:
        """Get all products from database"""
        self.cursor.execute("SELECT * FROM products ORDER BY sku")
        return self.cursor.fetchall()
    
    def get_products_dataframe(self) -> pd.DataFrame:
        """Get products as pandas DataFrame"""
        query = "SELECT * FROM products"
        return pd.read_sql_query(query, self.conn)
    
    def find_matching_products(self, specs: Dict) -> List[Tuple]:
        """Find products matching given specifications"""
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        
        if specs.get('voltage'):
            query += " AND voltage = ?"
            params.append(specs['voltage'])
        
        if specs.get('conductor_material'):
            query += " AND conductor_material = ?"
            params.append(specs['conductor_material'])
        
        if specs.get('diameter'):
            query += " AND diameter = ?"
            params.append(specs['diameter'])
        
        self.cursor.execute(query, params)
        return self.cursor.fetchall()
    
    def get_test_cost(self, test_name: str) -> float:
        """Get cost for a specific test"""
        self.cursor.execute("SELECT cost FROM test_pricing WHERE test_name = ?", (test_name,))
        result = self.cursor.fetchone()
        return result[0] if result else 0.0
    
    def get_all_test_costs(self) -> Dict[str, float]:
        """Get all test costs as dictionary"""
        self.cursor.execute("SELECT test_name, cost FROM test_pricing")
        return dict(self.cursor.fetchall())
    
    def update_rfp_status(self, rfp_id: int, status: str):
        """Update RFP status"""
        self.cursor.execute("""
            UPDATE rfps 
            SET status = ?, processed_at = CURRENT_TIMESTAMP 
            WHERE id = ?
        """, (status, rfp_id))
        self.conn.commit()
    
    def save_rfp_response(self, rfp_id: int, sku: str, match_percent: float, 
                         total_cost: float, response_text: str):
        """Save generated RFP response"""
        self.cursor.execute("""
            INSERT INTO rfp_responses (rfp_id, recommended_sku, spec_match_percentage, 
                                      total_cost, response_text)
            VALUES (?, ?, ?, ?, ?)
        """, (rfp_id, sku, match_percent, total_cost, response_text))
        self.conn.commit()
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        stats = {}
        
        self.cursor.execute("SELECT COUNT(*) FROM products")
        stats['total_products'] = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM rfps WHERE status = 'pending'")
        stats['pending_rfps'] = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM rfps WHERE status = 'processed'")
        stats['processed_rfps'] = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM test_pricing")
        stats['total_tests'] = self.cursor.fetchone()[0]
        
        return stats
    
    def close(self):
        """Close database connection"""
        self.conn.close()
        print("✅ Database connection closed")

# Test the database
if __name__ == "__main__":
    db = RFPDatabase()
    stats = db.get_statistics()
    print("\n📊 Database Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    db.close()