import googlemaps
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class DeliveryTracker:
    def __init__(self, api_key: str = None):
        self.gmaps = googlemaps.Client(key=api_key) if api_key and api_key != 'your-google-maps-api-key' else None

    def get_tracking_info(self, order) -> Dict:
        """Get real-time tracking information for an order"""
        try:
            tracking_info = {
                'current_status': order.status.value,
                'current_location': None,
                'delivery_partner': None,
                'estimated_time': None,
                'distance_remaining': None,
                'route': None
            }

            # Get delivery partner info
            if order.delivery_partner:
                tracking_info['delivery_partner'] = {
                    'name': order.delivery_partner.full_name,
                    'phone': order.delivery_partner.phone
                }

            # Get latest tracking entry
            latest_tracking = order.tracking.order_by('timestamp').first()
            if latest_tracking:
                tracking_info['current_location'] = {
                    'latitude': latest_tracking.latitude,
                    'longitude': latest_tracking.longitude,
                    'timestamp': latest_tracking.timestamp.isoformat()
                }

                # Calculate route and ETA if Google Maps is configured
                if self.gmaps and order.delivery_latitude and order.delivery_longitude:
                    route_info = self.calculate_route(
                        (latest_tracking.latitude, latest_tracking.longitude),
                        (order.delivery_latitude, order.delivery_longitude)
                    )
                    if route_info:
                        tracking_info.update(route_info)

            return tracking_info

        except Exception as e:
            logger.error(f"Error getting tracking info: {str(e)}")
            return {}

    def calculate_route(self, origin: Tuple[float, float], destination: Tuple[float, float]) -> Optional[Dict]:
        """Calculate route between two points using Google Maps"""
        try:
            if not self.gmaps:
                return None

            # Get directions
            directions_result = self.gmaps.directions(
                origin=origin,
                destination=destination,
                mode="driving",
                departure_time=datetime.now()
            )

            if not directions_result:
                return None

            route = directions_result[0]
            leg = route['legs'][0]

            return {
                'estimated_time': leg['duration']['text'],
                'distance_remaining': leg['distance']['text'],
                'route': {
                    'polyline': route['overview_polyline']['points'],
                    'duration_seconds': leg['duration']['value'],
                    'distance_meters': leg['distance']['value'],
                    'steps': [
                        {
                            'instruction': step['html_instructions'],
                            'distance': step['distance']['text'],
                            'duration': step['duration']['text']
                        }
                        for step in leg['steps'][:5]  # Limit to first 5 steps
                    ]
                }
            }

        except Exception as e:
            logger.error(f"Error calculating route: {str(e)}")
            return None

    def update_delivery_location(self, order_id: int, latitude: float, longitude: float, status: str = None) -> bool:
        """Update delivery partner's current location"""
        try:
            from models import db, DeliveryTracking

            tracking = DeliveryTracking(
                order_id=order_id,
                latitude=latitude,
                longitude=longitude,
                status=status,
                timestamp=datetime.utcnow()
            )

            db.session.add(tracking)
            db.session.commit()

            return True

        except Exception as e:
            logger.error(f"Error updating delivery location: {str(e)}")
            db.session.rollback()
            return False

    def estimate_delivery_time(self, pharmacy_location: Tuple[float, float],
                             delivery_location: Tuple[float, float]) -> Optional[Dict]:
        """Estimate delivery time between pharmacy and delivery address"""
        try:
            if not self.gmaps:
                # Fallback estimation without Google Maps
                distance = self._calculate_straight_distance(pharmacy_location, delivery_location)
                # Assume average speed of 30 km/h in city
                time_minutes = int((distance / 30) * 60)
                return {
                    'estimated_minutes': time_minutes,
                    'estimated_text': f"{time_minutes} minutes"
                }

            # Use Google Maps for accurate estimation
            matrix = self.gmaps.distance_matrix(
                origins=[pharmacy_location],
                destinations=[delivery_location],
                mode="driving",
                departure_time=datetime.now()
            )

            if matrix['status'] == 'OK':
                element = matrix['rows'][0]['elements'][0]
                if element['status'] == 'OK':
                    return {
                        'estimated_minutes': element['duration']['value'] // 60,
                        'estimated_text': element['duration']['text'],
                        'distance_km': element['distance']['value'] / 1000,
                        'distance_text': element['distance']['text']
                    }

            return None

        except Exception as e:
            logger.error(f"Error estimating delivery time: {str(e)}")
            return None

    def _calculate_straight_distance(self, point1: Tuple[float, float],
                                   point2: Tuple[float, float]) -> float:
        """Calculate straight-line distance between two points in km"""
        from math import radians, sin, cos, sqrt, atan2

        lat1, lon1 = point1
        lat2, lon2 = point2

        R = 6371  # Earth's radius in km

        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))

        return R * c

    def get_pharmacy_route_options(self, user_location: Tuple[float, float],
                                  pharmacies: List[Dict]) -> List[Dict]:
        """Get route options from multiple pharmacies to user location"""
        try:
            route_options = []

            for pharmacy in pharmacies:
                pharmacy_location = (pharmacy['latitude'], pharmacy['longitude'])
                estimation = self.estimate_delivery_time(pharmacy_location, user_location)

                if estimation:
                    route_options.append({
                        'pharmacy_id': pharmacy['id'],
                        'pharmacy_name': pharmacy['name'],
                        'estimated_time': estimation['estimated_text'],
                        'estimated_minutes': estimation['estimated_minutes'],
                        'distance': estimation.get('distance_text', 'N/A')
                    })

            # Sort by estimated time
            route_options.sort(key=lambda x: x['estimated_minutes'])

            return route_options

        except Exception as e:
            logger.error(f"Error getting pharmacy route options: {str(e)}")
            return []

    def simulate_delivery_progress(self, order_id: int, steps: int = 5):
        """Simulate delivery progress for testing purposes"""
        try:
            from models import db, Order, OrderStatus
            import time
            import random

            order = Order.query.get(order_id)
            if not order:
                return False

            # Get pharmacy location (simulated)
            start_lat = 28.6139  # Example: Delhi coordinates
            start_lon = 77.2090

            # Get delivery location
            end_lat = order.delivery_latitude or 28.6229
            end_lon = order.delivery_longitude or 77.2165

            # Update order status
            order.status = OrderStatus.OUT_FOR_DELIVERY
            db.session.commit()

            # Simulate movement
            for i in range(steps):
                progress = (i + 1) / steps
                current_lat = start_lat + (end_lat - start_lat) * progress
                current_lon = start_lon + (end_lon - start_lon) * progress

                # Add some randomness
                current_lat += random.uniform(-0.001, 0.001)
                current_lon += random.uniform(-0.001, 0.001)

                status = f"Step {i+1}/{steps}"
                if i == steps - 1:
                    status = "Arriving at destination"

                self.update_delivery_location(order_id, current_lat, current_lon, status)
                time.sleep(2)  # Wait 2 seconds between updates

            # Mark as delivered
            order.status = OrderStatus.DELIVERED
            order.actual_delivery = datetime.utcnow()
            db.session.commit()

            return True

        except Exception as e:
            logger.error(f"Error simulating delivery: {str(e)}")
            return False