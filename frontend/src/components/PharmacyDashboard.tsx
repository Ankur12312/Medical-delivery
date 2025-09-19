import React, { useState, useEffect } from 'react';
import { Container, Grid, Paper, Typography, Box, Card, CardContent, Button, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip, IconButton } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import InventoryIcon from '@mui/icons-material/Inventory';
import AssignmentIcon from '@mui/icons-material/Assignment';
import LocalShippingIcon from '@mui/icons-material/LocalShipping';
import AnalyticsIcon from '@mui/icons-material/Analytics';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import HourglassEmptyIcon from '@mui/icons-material/HourglassEmpty';
import VisibilityIcon from '@mui/icons-material/Visibility';

const PharmacyDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    pendingOrders: 0,
    completedToday: 0,
    totalInventory: 0,
    lowStockItems: 0,
    recentOrders: []
  });

  useEffect(() => {
    fetchPharmacyStats();
  }, []);

  const fetchPharmacyStats = async () => {
    try {
      const token = localStorage.getItem('token');

      // In a real app, these would be pharmacy-specific endpoints
      const ordersResponse = await fetch('/api/orders', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (ordersResponse.ok) {
        const ordersData = await ordersResponse.json();
        const pendingOrders = ordersData.orders?.filter((order: any) =>
          ['pending', 'confirmed'].includes(order.status)
        ) || [];

        const today = new Date().toDateString();
        const completedToday = ordersData.orders?.filter((order: any) =>
          order.status === 'delivered' && new Date(order.updated_at).toDateString() === today
        ) || [];

        setStats(prev => ({
          ...prev,
          pendingOrders: pendingOrders.length,
          completedToday: completedToday.length,
          recentOrders: ordersData.orders?.slice(0, 5) || []
        }));
      }

      // Mock inventory data
      setStats(prev => ({
        ...prev,
        totalInventory: 1247,
        lowStockItems: 23
      }));
    } catch (error) {
      console.error('Error fetching pharmacy stats:', error);
    }
  };

  const handleOrderAction = async (orderId: number, action: string) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/pharmacy/orders/${orderId}/${action}`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        fetchPharmacyStats(); // Refresh data
      }
    } catch (error) {
      console.error('Error updating order:', error);
    }
  };

  const quickActions = [
    {
      title: 'Manage Inventory',
      description: 'Add, update, and track medicine stock levels',
      icon: <InventoryIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/pharmacy/inventory'),
      color: '#4CAF50',
    },
    {
      title: 'Process Orders',
      description: 'Review and process incoming prescription orders',
      icon: <AssignmentIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/pharmacy/orders'),
      color: '#2196F3',
    },
    {
      title: 'Delivery Management',
      description: 'Coordinate with delivery partners and track shipments',
      icon: <LocalShippingIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/pharmacy/deliveries'),
      color: '#FF9800',
    },
    {
      title: 'Analytics',
      description: 'View sales reports and business insights',
      icon: <AnalyticsIcon sx={{ fontSize: 40 }} />,
      action: () => navigate('/pharmacy/analytics'),
      color: '#9C27B0',
    },
  ];

  const getStatusColor = (status: string) => {
    const colors: any = {
      pending: 'warning',
      confirmed: 'info',
      processing: 'info',
      out_for_delivery: 'primary',
      delivered: 'success',
      cancelled: 'error',
    };
    return colors[status] || 'default';
  };

  return (
    <Container maxWidth="lg">
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" gutterBottom>
          Pharmacy Dashboard
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Manage your pharmacy operations, inventory, and orders
        </Typography>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Pending Orders
                  </Typography>
                  <Typography variant="h4" component="div">
                    {stats.pendingOrders}
                  </Typography>
                </Box>
                <HourglassEmptyIcon sx={{ fontSize: 40, color: '#FF9800' }} />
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
                Total Inventory Items
              </Typography>
              <Typography variant="h4" component="div">
                {stats.totalInventory}
              </Typography>
              <Typography variant="body2" color="success.main">
                In stock
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Low Stock Alerts
              </Typography>
              <Typography variant="h4" component="div" color="error.main">
                {stats.lowStockItems}
              </Typography>
              <Typography variant="body2" color="error.main">
                Need restock
              </Typography>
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
                  Manage
                </Button>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Recent Orders */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Recent Orders
            </Typography>
            {stats.recentOrders.length === 0 ? (
              <Typography variant="body2" color="text.secondary">
                No recent orders to process.
              </Typography>
            ) : (
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Order #</TableCell>
                      <TableCell>Customer</TableCell>
                      <TableCell>Items</TableCell>
                      <TableCell>Amount</TableCell>
                      <TableCell>Status</TableCell>
                      <TableCell>Actions</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {stats.recentOrders.map((order: any) => (
                      <TableRow key={order.id}>
                        <TableCell>{order.order_number}</TableCell>
                        <TableCell>Patient #{order.customer_id}</TableCell>
                        <TableCell>{order.items_count}</TableCell>
                        <TableCell>₹{order.total_amount}</TableCell>
                        <TableCell>
                          <Chip
                            label={order.status}
                            color={getStatusColor(order.status) as any}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          <IconButton
                            size="small"
                            onClick={() => navigate(`/pharmacy/orders/${order.id}`)}
                          >
                            <VisibilityIcon />
                          </IconButton>
                          {order.status === 'pending' && (
                            <Button
                              size="small"
                              onClick={() => handleOrderAction(order.id, 'confirm')}
                              sx={{ ml: 1 }}
                            >
                              Confirm
                            </Button>
                          )}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            )}
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Inventory Alerts
            </Typography>
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom color="error.main">
                ⚠️ Low Stock Items
              </Typography>
              <Typography variant="body2" color="text.secondary">
                23 items need restocking. Review inventory to maintain service levels.
              </Typography>
              <Button size="small" sx={{ mt: 1 }}>
                View Details
              </Button>
            </Box>
          </Paper>

          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Today's Summary
            </Typography>
            <Box sx={{ mb: 2 }}>
              <Typography variant="body2" color="text.secondary">
                Orders Processed: {stats.completedToday}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Pending Orders: {stats.pendingOrders}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Revenue Today: ₹{stats.completedToday * 450} (avg)
              </Typography>
            </Box>
            <Button
              onClick={() => navigate('/pharmacy/analytics')}
              variant="outlined"
              size="small"
            >
              View Full Report
            </Button>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default PharmacyDashboard;