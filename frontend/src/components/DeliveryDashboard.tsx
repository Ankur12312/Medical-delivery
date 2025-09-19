import React, { useState, useEffect } from 'react';
import { Container, Grid, Paper, Typography, Box, Card, CardContent, Button, List, ListItem, ListItemText, ListItemSecondaryAction, Chip, LinearProgress } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import DeliveryDiningIcon from '@mui/icons-material/DeliveryDining';
import MapIcon from '@mui/icons-material/Map';
import AssignmentTurnedInIcon from '@mui/icons-material/AssignmentTurnedIn';
import TimelineIcon from '@mui/icons-material/Timeline';
import NavigationIcon from '@mui/icons-material/Navigation';
import LocationOnIcon from '@mui/icons-material/LocationOn';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';

const DeliveryDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    activeDeliveries: 0,
    completedToday: 0,
    totalEarnings: 0,
    completionRate: 0,
    assignedOrders: [] as any[]
  });

  const [locationStatus, setLocationStatus] = useState({
    isOnline: false,
    currentLocation: null as { lat: number; lng: number } | null
  });

  useEffect(() => {
    fetchDeliveryStats();
    checkLocationStatus();
  }, []);

  const fetchDeliveryStats = async () => {
    try {
      const token = localStorage.getItem('token');

      // In a real app, these would be delivery-partner-specific endpoints
      const ordersResponse = await fetch('/api/delivery/orders', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (ordersResponse.ok) {
        const ordersData = await ordersResponse.json();
        const activeDeliveries = ordersData.orders?.filter((order: any) =>
          order.status === 'out_for_delivery'
        ) || [];

        const today = new Date().toDateString();
        const completedToday = ordersData.orders?.filter((order: any) =>
          order.status === 'delivered' && new Date(order.updated_at).toDateString() === today
        ) || [];

        setStats(prev => ({
          ...prev,
          activeDeliveries: activeDeliveries.length,
          completedToday: completedToday.length,
          assignedOrders: ordersData.orders?.slice(0, 5) || [],
          totalEarnings: completedToday.length * 50, // ₹50 per delivery
          completionRate: 92 // Mock completion rate
        }));
      }
    } catch (error) {
      console.error('Error fetching delivery stats:', error);
      // Mock data for demo
      setStats({
        activeDeliveries: 2,
        completedToday: 8,
        totalEarnings: 400,
        completionRate: 92,
        assignedOrders: [
          { id: 1, order_number: 'ORD001', customer_name: 'John Doe', address: '123 Main St', status: 'out_for_delivery', items_count: 3 },
          { id: 2, order_number: 'ORD002', customer_name: 'Jane Smith', address: '456 Oak Ave', status: 'confirmed', items_count: 2 }
        ] as any[]
      });
    }
  };

  const checkLocationStatus = () => {
    // Check if geolocation is available and get current location
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLocationStatus({
            isOnline: true,
            currentLocation: {
              lat: position.coords.latitude,
              lng: position.coords.longitude
            }
          });
        },
        (error) => {
          console.log('Location access denied');
          setLocationStatus({ isOnline: false, currentLocation: null });
        }
      );
    }
  };

  const toggleOnlineStatus = () => {
    setLocationStatus(prev => ({ ...prev, isOnline: !prev.isOnline }));
  };

  const updateDeliveryStatus = async (orderId: number, status: string) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/delivery/orders/${orderId}/status`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ status })
      });

      if (response.ok) {
        fetchDeliveryStats(); // Refresh data
      }
    } catch (error) {
      console.error('Error updating delivery status:', error);
    }
  };

  const quickActions = [
    {
      title: 'View Map',
      description: 'See delivery routes and navigate to destinations',
      icon: <MapIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/delivery/map'),
      color: '#4CAF50',
    },
    {
      title: 'Active Deliveries',
      description: 'Manage your current delivery assignments',
      icon: <DeliveryDiningIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/delivery/active'),
      color: '#2196F3',
    },
    {
      title: 'Delivery History',
      description: 'View completed deliveries and earnings',
      icon: <AssignmentTurnedInIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/delivery/history'),
      color: '#FF9800',
    },
    {
      title: 'Performance',
      description: 'Track your delivery metrics and ratings',
      icon: <TimelineIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/delivery/performance'),
      color: '#9C27B0',
    },
  ];

  const getStatusColor = (status: string) => {
    const colors: any = {
      confirmed: 'info',
      out_for_delivery: 'primary',
      delivered: 'success'
    };
    return colors[status] || 'default';
  };

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" gutterBottom>
          Delivery Partner Dashboard
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Manage your deliveries and track your performance
        </Typography>
      </Box>

      {/* Online Status */}
      <Paper sx={{ p: 3, mb: 3, backgroundColor: locationStatus.isOnline ? '#e8f5e8' : '#fff3e0' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <LocationOnIcon sx={{
              color: locationStatus.isOnline ? '#4CAF50' : '#FF9800',
              mr: 2,
              fontSize: 30
            }} />
            <Box>
              <Typography variant="h6">
                Status: {locationStatus.isOnline ? 'Online' : 'Offline'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {locationStatus.isOnline
                  ? 'You are available for new deliveries'
                  : 'Go online to receive delivery assignments'
                }
              </Typography>
            </Box>
          </Box>
          <Button
            variant="contained"
            onClick={toggleOnlineStatus}
            color={locationStatus.isOnline ? 'error' : 'success'}
            startIcon={locationStatus.isOnline ? <LocationOnIcon /> : <NavigationIcon />}
          >
            {locationStatus.isOnline ? 'Go Offline' : 'Go Online'}
          </Button>
        </Box>
      </Paper>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Active Deliveries
                  </Typography>
                  <Typography variant="h4" component="div">
                    {stats.activeDeliveries}
                  </Typography>
                </Box>
                <DeliveryDiningIcon sx={{ fontSize: 40, color: '#2196F3' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Completed Today
                  </Typography>
                  <Typography variant="h4" component="div">
                    {stats.completedToday}
                  </Typography>
                </Box>
                <CheckCircleIcon sx={{ fontSize: 40, color: '#4CAF50' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Today's Earnings
              </Typography>
              <Typography variant="h4" component="div">
                ₹{stats.totalEarnings}
              </Typography>
              <Typography variant="body2" color="success.main">
                +₹50 per delivery
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Completion Rate
              </Typography>
              <Typography variant="h4" component="div">
                {stats.completionRate}%
              </Typography>
              <Box sx={{ mt: 1 }}>
                <LinearProgress
                  variant="determinate"
                  value={stats.completionRate}
                  sx={{ height: 8, borderRadius: 4 }}
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Quick Actions */}
      <Typography variant="h5" gutterBottom sx={{ mb: 2 }}>
        Quick Actions
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {quickActions.map((action, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card sx={{
              height: '100%',
              cursor: 'pointer',
              transition: '0.3s',
              '&:hover': { transform: 'scale(1.02)', boxShadow: 3 }
            }}>
              <CardContent sx={{ textAlign: 'center' }}>
                <Box sx={{ color: action.color, mb: 2 }}>{action.icon}</Box>
                <Typography variant="h6" gutterBottom>
                  {action.title}
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  {action.description}
                </Typography>
                <Button
                  variant="contained"
                  size="small"
                  onClick={action.action}
                  sx={{ backgroundColor: action.color }}
                >
                  Open
                </Button>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Assigned Orders */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Assigned Deliveries
            </Typography>
            {stats.assignedOrders.length === 0 ? (
              <Typography variant="body2" color="text.secondary">
                No deliveries assigned. Go online to receive new assignments!
              </Typography>
            ) : (
              <List>
                {stats.assignedOrders.map((order: any) => (
                  <ListItem key={order.id} divider>
                    <ListItemText
                      primary={`Order #${order.order_number}`}
                      secondary={
                        <Box>
                          <Typography variant="body2">
                            Customer: {order.customer_name || `Customer #${order.customer_id}`}
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            Address: {order.address || 'Address not available'}
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            Items: {order.items_count}
                          </Typography>
                        </Box>
                      }
                    />
                    <ListItemSecondaryAction>
                      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 1 }}>
                        <Chip
                          label={order.status}
                          color={getStatusColor(order.status) as any}
                          size="small"
                        />
                        {order.status === 'confirmed' && (
                          <Button
                            size="small"
                            variant="contained"
                            onClick={() => updateDeliveryStatus(order.id, 'out_for_delivery')}
                          >
                            Start Delivery
                          </Button>
                        )}
                        {order.status === 'out_for_delivery' && (
                          <Button
                            size="small"
                            variant="contained"
                            color="success"
                            onClick={() => updateDeliveryStatus(order.id, 'delivered')}
                          >
                            Mark Delivered
                          </Button>
                        )}
                      </Box>
                    </ListItemSecondaryAction>
                  </ListItem>
                ))}
              </List>
            )}
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Today's Summary
            </Typography>
            <Box sx={{ mb: 2 }}>
              <Typography variant="body2" color="text.secondary">
                Deliveries Completed: {stats.completedToday}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Active Deliveries: {stats.activeDeliveries}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Total Earnings: ₹{stats.totalEarnings}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Completion Rate: {stats.completionRate}%
              </Typography>
            </Box>
          </Paper>

          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Tips for Success
            </Typography>
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                🚀 Stay Online
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Keep your status online during peak hours to receive more orders.
              </Typography>
            </Box>
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                📱 Update Status
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Keep customers informed by updating delivery status promptly.
              </Typography>
            </Box>
            <Box>
              <Typography variant="subtitle2" gutterBottom>
                ⭐ Customer Service
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Maintain high ratings with excellent customer service.
              </Typography>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default DeliveryDashboard;