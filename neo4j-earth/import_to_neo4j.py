#!/usr/bin/env python3
"""
Neo4j 地球数据导入脚本
将GeoJSON格式的国家数据导入到Neo4j数据库

使用方法:
    python import_to_neo4j.py [--clear] [--limit N]

依赖安装:
    pip install neo4j geojson requests shapely
"""

import argparse
import json
import sys
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass

try:
    from neo4j import GraphDatabase
except ImportError:
    print("错误: 请先安装neo4j驱动")
    print("运行: pip install neo4j")
    sys.exit(1)

try:
    import geojson
except ImportError:
    print("错误: 请先安装geojson库")
    print("运行: pip install geojson")
    sys.exit(1)

try:
    import requests
except ImportError:
    print("错误: 请先安装requests库")
    print("运行: pip install requests")
    sys.exit(1)


@dataclass
class Neo4jConfig:
    uri: str = "bolt://localhost:7687"
    user: str = "neo4j"
    password: str = "password"
    database: str = "neo4j"


class Neo4jEarthImporter:
    def __init__(self, config: Neo4jConfig):
        self.config = config
        self.driver = None
        
    def connect(self) -> bool:
        try:
            self.driver = GraphDatabase.driver(
                self.config.uri,
                auth=(self.config.user, self.config.password)
            )
            self.driver.verify_connectivity()
            print(f"成功连接到Neo4j: {self.config.uri}")
            return True
        except Exception as e:
            print(f"连接失败: {e}")
            return False
    
    def close(self):
        if self.driver:
            self.driver.close()
            print("连接已关闭")
    
    def clear_database(self):
        with self.driver.session(database=self.config.database) as session:
            session.run("MATCH (n) DETACH DELETE n")
            print("数据库已清空")
    
    def load_geojson_data(self, url: str = None) -> List[Dict]:
        if url is None:
            url = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json"
        
        print(f"正在从 {url} 加载数据...")
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        features = []
        for feature in data.get("objects", {}).get("countries", {}).get("geometries", []):
            props = feature.get("properties", {})
            features.append({
                "id": props.get("id", feature.get("id")),
                "name": props.get("name", "Unknown"),
                "geometry": feature.get("geometry")
            })
        
        print(f"加载了 {len(features)} 个国家")
        return features
    
    def import_countries(self, countries: List[Dict]) -> int:
        with self.driver.session(database=self.config.database) as session:
            query = """
            MERGE (c:Country {id: $id})
            SET c.name = $name
            RETURN c
            """
            
            count = 0
            for country in countries:
                session.run(query, id=str(country["id"]), name=country["name"])
                count += 1
                if count % 50 == 0:
                    print(f"已导入 {count}/{len(countries)} 个国家...")
            
            print(f"成功导入 {count} 个国家节点")
            return count
    
    def import_borders(self, countries: List[Dict]) -> int:
        border_count = 0
        country_map = {c["id"]: c for c in countries}
        
        with self.driver.session(database=self.config.database) as session:
            for i, country1 in enumerate(countries):
                for country2 in countries[i+1:]:
                    if self._countries_share_border(country1, country2):
                        session.run("""
                            MATCH (c1:Country {id: $id1}), (c2:Country {id: $id2})
                            MERGE (c1)-[:BORDERS]->(c2)
                        """, id1=str(country1["id"]), id2=str(country2["id"]))
                        border_count += 1
            
            print(f"成功创建 {border_count} 条边界关系")
            return border_count
    
    def _countries_share_border(self, country1: Dict, country2: Dict) -> bool:
        try:
            geom1 = country1.get("geometry")
            geom2 = country2.get("geometry")
            
            if not geom1 or not geom2:
                return False
            
            if geom1.get("type") == "Polygon" and geom2.get("type") == "Polygon":
                coords1 = geom1.get("coordinates", [])
                coords2 = geom2.get("coordinates", [])
                
                if not coords1 or not coords2:
                    return False
                
                for ring1 in coords1:
                    for ring2 in coords2:
                        if self._rings_intersect(ring1, ring2):
                            return True
            
            elif geom1.get("type") == "MultiPolygon" and geom2.get("type") == "MultiPolygon":
                for poly1 in geom1.get("coordinates", []):
                    for poly2 in geom2.get("coordinates", []):
                        for ring1 in poly1:
                            for ring2 in poly2:
                                if self._rings_intersect(ring1, ring2):
                                    return True
            
            elif geom1.get("type") == "Polygon" and geom2.get("type") == "MultiPolygon":
                for poly2 in geom2.get("coordinates", []):
                    for ring1 in geom1.get("coordinates", []):
                        for ring2 in poly2:
                            if self._rings_intersect(ring1, ring2):
                                return True
            
            elif geom1.get("type") == "MultiPolygon" and geom2.get("type") == "Polygon":
                for poly1 in geom1.get("coordinates", []):
                    for ring1 in poly1:
                        for ring2 in geom2.get("coordinates", []):
                            if self._rings_intersect(ring1, ring2):
                                return True
            
        except Exception as e:
            return False
        
        return False
    
    def _rings_intersect(self, ring1: List, ring2: List, tolerance: float = 0.1) -> bool:
        if not ring1 or not ring2 or len(ring1) < 2 or len(ring2) < 2:
            return False
        
        for i in range(len(ring1) - 1):
            for j in range(len(ring2) - 1):
                if self._line_segments_intersect(
                    ring1[i], ring1[i+1],
                    ring2[j], ring2[j+1],
                    tolerance
                ):
                    return True
        
        return False
    
    def _line_segments_intersect(self, p1: List, p2: List, p3: List, p4: List, tolerance: float) -> bool:
        x1, y1 = p1[0], p1[1]
        x2, y2 = p2[0], p2[1]
        x3, y3 = p3[0], p3[1]
        x4, y4 = p4[0], p4[1]
        
        denom = (y4 - y3) * (x2 - x1) - (x4 - x3) * (y2 - y1)
        if abs(denom) < 1e-10:
            return False
        
        ua = ((x4 - x3) * (y1 - y3) - (y4 - y3) * (x1 - x3)) / denom
        ub = ((x2 - x1) * (y1 - y3) - (y2 - y1) * (x1 - x3)) / denom
        
        if abs(ua - ub) < tolerance:
            return True
        
        return False
    
    def run(self, clear: bool = False, limit: int = None):
        if not self.connect():
            return False
        
        try:
            if clear:
                self.clear_database()
            
            countries = self.load_geojson_data()
            
            if limit:
                countries = countries[:limit]
                print(f"限制导入数量: {limit}")
            
            self.import_countries(countries)
            self.import_borders(countries)
            
            with self.driver.session(database=self.config.database) as session:
                result = session.run("MATCH (c:Country) RETURN count(c) AS count")
                country_count = result.single()["count"]
                
                result = session.run("MATCH ()-[r:BORDERS]->() RETURN count(r) AS count")
                border_count = result.single()["count"]
                
                print(f"\n导入完成统计:")
                print(f"  - 国家节点: {country_count}")
                print(f"  - 边界关系: {border_count}")
            
            return True
            
        finally:
            self.close()


def main():
    parser = argparse.ArgumentParser(description="Neo4j地球数据导入工具")
    parser.add_argument("--uri", default="bolt://localhost:7687", help="Neo4j连接URI")
    parser.add_argument("--user", default="neo4j", help="Neo4j用户名")
    parser.add_argument("--password", default="password", help="Neo4j密码")
    parser.add_argument("--database", default="neo4j", help="数据库名称")
    parser.add_argument("--clear", action="store_true", help="导入前清空数据库")
    parser.add_argument("--limit", type=int, default=None, help="限制导入国家数量")
    
    args = parser.parse_args()
    
    config = Neo4jConfig(
        uri=args.uri,
        user=args.user,
        password=args.password,
        database=args.database
    )
    
    importer = Neo4jEarthImporter(config)
    success = importer.run(clear=args.clear, limit=args.limit)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
