# backend/anomaly_detector.py
"""
Anomaly detection and health alerts system
Monitors lab values, trends, and generates alerts
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from backend.database import db_manager

class AnomalyDetector:
    """Detect health anomalies and generate alerts"""
    
    def __init__(self):
        # Define normal ranges for common tests
        self.normal_ranges = {
            'hemoglobin': {'min': 13.5, 'max': 17.5, 'unit': 'g/dL', 'critical_low': 7, 'critical_high': 20},
            'glucose': {'min': 70, 'max': 100, 'unit': 'mg/dL', 'critical_low': 50, 'critical_high': 400},
            'cholesterol': {'min': 0, 'max': 200, 'unit': 'mg/dL', 'critical_low': 0, 'critical_high': 300},
            'blood_pressure_systolic': {'min': 90, 'max': 120, 'unit': 'mmHg', 'critical_low': 70, 'critical_high': 180},
            'blood_pressure_diastolic': {'min': 60, 'max': 80, 'unit': 'mmHg', 'critical_low': 40, 'critical_high': 120},
            'heart_rate': {'min': 60, 'max': 100, 'unit': 'bpm', 'critical_low': 40, 'critical_high': 150},
            'temperature': {'min': 36.1, 'max': 37.2, 'unit': '°C', 'critical_low': 35, 'critical_high': 39.5},
            'weight': {'min': 40, 'max': 150, 'unit': 'kg'},  # Very broad range
            'creatinine': {'min': 0.7, 'max': 1.3, 'unit': 'mg/dL', 'critical_low': 0, 'critical_high': 5},
            'hba1c': {'min': 4, 'max': 5.6, 'unit': '%', 'critical_low': 0, 'critical_high': 10},
        }
    
    def check_value_threshold(self, test_name: str, value: float) -> Dict:
        """Check if a value is within normal/critical ranges"""
        test_name_lower = test_name.lower()
        
        # Find matching range
        range_info = None
        for key in self.normal_ranges:
            if key in test_name_lower:
                range_info = self.normal_ranges[key]
                break
        
        if not range_info:
            return {'status': 'unknown', 'severity': 'none', 'alert': False}
        
        result = {
            'test_name': test_name,
            'value': value,
            'unit': range_info.get('unit', ''),
            'normal_range': f"{range_info['min']}-{range_info['max']}",
            'alert': False,
            'severity': 'normal'
        }
        
        # Check critical ranges first
        if 'critical_low' in range_info and value < range_info['critical_low']:
            result['status'] = 'critically_low'
            result['severity'] = 'critical'
            result['alert'] = True
            result['message'] = f"{test_name} is critically low ({value} {range_info['unit']}). Immediate medical attention recommended."
        
        elif 'critical_high' in range_info and value > range_info['critical_high']:
            result['status'] = 'critically_high'
            result['severity'] = 'critical'
            result['alert'] = True
            result['message'] = f"{test_name} is critically high ({value} {range_info['unit']}). Immediate medical attention recommended."
        
        # Check normal ranges
        elif value < range_info['min']:
            result['status'] = 'low'
            result['severity'] = 'medium'
            result['alert'] = True
            result['message'] = f"{test_name} is below normal range ({value} {range_info['unit']}). Normal: {range_info['min']}-{range_info['max']}"
        
        elif value > range_info['max']:
            result['status'] = 'high'
            result['severity'] = 'medium'
            result['alert'] = True
            result['message'] = f"{test_name} is above normal range ({value} {range_info['unit']}). Normal: {range_info['min']}-{range_info['max']}"
        
        else:
            result['status'] = 'normal'
            result['severity'] = 'none'
            result['message'] = f"{test_name} is within normal range."
        
        return result
    
    def analyze_trend(self, values: List[float], dates: List[datetime], test_name: str) -> Dict:
        """Analyze trend in test results over time"""
        if len(values) < 2:
            return {'trend': 'insufficient_data', 'alert': False}
        
        # Convert to numpy arrays
        values_arr = np.array(values)
        
        # Calculate statistics
        mean_value = np.mean(values_arr)
        std_dev = np.std(values_arr)
        
        # Calculate trend (simple linear regression)
        x = np.arange(len(values))
        coefficients = np.polyfit(x, values_arr, 1)
        slope = coefficients[0]
        
        # Determine trend direction
        if abs(slope) < (std_dev * 0.1):  # Less than 10% of std dev
            trend_direction = 'stable'
        elif slope > 0:
            trend_direction = 'increasing'
        else:
            trend_direction = 'decreasing'
        
        # Calculate percentage change
        if len(values) >= 2:
            percent_change = ((values[-1] - values[0]) / values[0]) * 100 if values[0] != 0 else 0
        else:
            percent_change = 0
        
        # Check if trend is concerning
        alert = False
        severity = 'low'
        message = f"{test_name} trend: {trend_direction}"
        
        if abs(percent_change) > 20:  # More than 20% change
            alert = True
            severity = 'medium'
            message = f"⚠️ {test_name} has changed by {percent_change:.1f}% over time. Trend: {trend_direction}"
        
        return {
            'test_name': test_name,
            'trend': trend_direction,
            'slope': slope,
            'percent_change': round(percent_change, 2),
            'mean': round(mean_value, 2),
            'std_dev': round(std_dev, 2),
            'alert': alert,
            'severity': severity,
            'message': message,
            'data_points': len(values)
        }
    
    def detect_outliers(self, values: List[float], test_name: str) -> Dict:
        """Detect outliers using IQR method"""
        if len(values) < 4:
            return {'outliers': [], 'alert': False}
        
        values_arr = np.array(values)
        
        q1 = np.percentile(values_arr, 25)
        q3 = np.percentile(values_arr, 75)
        iqr = q3 - q1
        
        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)
        
        outliers = []
        for i, value in enumerate(values):
            if value < lower_bound or value > upper_bound:
                outliers.append({
                    'index': i,
                    'value': value,
                    'type': 'low' if value < lower_bound else 'high'
                })
        
        alert = len(outliers) > 0
        
        return {
            'test_name': test_name,
            'outliers': outliers,
            'outlier_count': len(outliers),
            'alert': alert,
            'severity': 'medium' if alert else 'none',
            'message': f"Found {len(outliers)} outlier(s) in {test_name} results" if alert else "No outliers detected"
        }
    
    def check_user_health(self, user_id: str) -> List[Dict]:
        """Comprehensive health check for user"""
        alerts = []
        
        # Get recent lab results (last 6 months)
        lab_results = db_manager.get_user_lab_results(
            user_id,
            start_date=datetime.now() - timedelta(days=180)
        )
        
        if not lab_results:
            return alerts
        
        # Group by test name
        tests_by_name = {}
        for result in lab_results:
            test_name = result.test_name.lower()
            if test_name not in tests_by_name:
                tests_by_name[test_name] = []
            tests_by_name[test_name].append(result)
        
        # Analyze each test
        for test_name, results in tests_by_name.items():
            # Check most recent value
            latest_result = max(results, key=lambda x: x.test_date)
            
            if latest_result.result_numeric is not None:
                threshold_check = self.check_value_threshold(
                    test_name,
                    latest_result.result_numeric
                )
                
                if threshold_check['alert']:
                    alerts.append({
                        'type': 'threshold',
                        'test_id': latest_result.id,
                        **threshold_check
                    })
            
            # Analyze trend if we have multiple results
            if len(results) >= 3:
                values = [r.result_numeric for r in results if r.result_numeric is not None]
                dates = [r.test_date for r in results if r.result_numeric is not None]
                
                if len(values) >= 3:
                    # Sort by date
                    sorted_pairs = sorted(zip(dates, values), key=lambda x: x[0])
                    dates_sorted = [d for d, v in sorted_pairs]
                    values_sorted = [v for d, v in sorted_pairs]
                    
                    trend_analysis = self.analyze_trend(values_sorted, dates_sorted, test_name)
                    
                    if trend_analysis['alert']:
                        alerts.append({
                            'type': 'trend',
                            **trend_analysis
                        })
        
        # Check vital signs
        vital_signs = db_manager.get_vital_signs_history(user_id, days=30)
        
        if vital_signs:
            latest_vitals = vital_signs[0]
            
            # Check blood pressure
            if latest_vitals.blood_pressure_systolic:
                bp_check = self.check_value_threshold(
                    'blood_pressure_systolic',
                    latest_vitals.blood_pressure_systolic
                )
                if bp_check['alert']:
                    alerts.append({
                        'type': 'vital_sign',
                        **bp_check
                    })
            
            # Check heart rate
            if latest_vitals.heart_rate:
                hr_check = self.check_value_threshold(
                    'heart_rate',
                    latest_vitals.heart_rate
                )
                if hr_check['alert']:
                    alerts.append({
                        'type': 'vital_sign',
                        **hr_check
                    })
        
        return alerts
    
    def save_alerts_to_db(self, user_id: str, alerts: List[Dict]):
        """Save detected alerts to database"""
        for alert in alerts:
            db_manager.create_alert(
                user_id=user_id,
                alert_type=alert.get('type', 'general'),
                severity=alert.get('severity', 'medium'),
                title=f"Health Alert: {alert.get('test_name', 'Unknown')}",
                message=alert.get('message', 'Alert detected'),
                related_test_id=alert.get('test_id')
            )
    
    def run_daily_health_check(self, user_id: str):
        """Run daily health check and generate alerts"""
        alerts = self.check_user_health(user_id)
        
        if alerts:
            self.save_alerts_to_db(user_id, alerts)
            print(f"✅ Generated {len(alerts)} alerts for user {user_id}")
        else:
            print(f"✅ No alerts for user {user_id}")
        
        return alerts

# Create global detector instance
anomaly_detector = AnomalyDetector()

# Convenience functions
def check_health(user_id: str):
    """Run health check for user"""
    return anomaly_detector.check_user_health(user_id)

def analyze_test_trend(user_id: str, test_name: str):
    """Analyze trend for specific test"""
    results = db_manager.get_user_lab_results(user_id, test_name=test_name)
    
    if len(results) < 2:
        return {'error': 'Insufficient data for trend analysis'}
    
    values = [r.result_numeric for r in results if r.result_numeric is not None]
    dates = [r.test_date for r in results if r.result_numeric is not None]
    
    # Sort by date
    sorted_pairs = sorted(zip(dates, values), key=lambda x: x[0])
    dates_sorted = [d for d, v in sorted_pairs]
    values_sorted = [v for d, v in sorted_pairs]
    
    return anomaly_detector.analyze_trend(values_sorted, dates_sorted, test_name)

# Test function
if __name__ == "__main__":
    print("Anomaly Detector Test")
    print("=" * 50)
    
    # Test threshold checking
    print("\n1. Testing threshold checks...")
    
    tests = [
        ('hemoglobin', 15.0),  # Normal
        ('glucose', 150),       # High
        ('blood_pressure_systolic', 160),  # High
        ('heart_rate', 55),     # Low but not critical
    ]
    
    for test_name, value in tests:
        result = anomaly_detector.check_value_threshold(test_name, value)
        print(f"\n{test_name} = {value}:")
        print(f"  Status: {result['status']}")
        print(f"  Severity: {result['severity']}")
        print(f"  Alert: {result['alert']}")
        if result['alert']:
            print(f"  Message: {result['message']}")
    
    # Test trend analysis
    print("\n\n2. Testing trend analysis...")
    
    glucose_values = [95, 98, 105, 110, 125, 135]  # Increasing trend
    dates = [datetime.now() - timedelta(days=30*i) for i in range(6, 0, -1)]
    
    trend_result = anomaly_detector.analyze_trend(glucose_values, dates, "glucose")
    print(f"\nGlucose Trend Analysis:")
    print(f"  Trend: {trend_result['trend']}")
    print(f"  Percent Change: {trend_result['percent_change']}%")
    print(f"  Alert: {trend_result['alert']}")
    if trend_result['alert']:
        print(f"  Message: {trend_result['message']}")