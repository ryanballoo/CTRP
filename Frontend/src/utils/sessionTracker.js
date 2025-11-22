import apiService from '../services/apiService';

class SessionTracker {
  constructor() {
    this.sessionId = null;
    this.activityInterval = null;
    this.isTracking = false;
  }

  async startSession() {
    try {
      if (this.isTracking) return;
      
      const response = await apiService.post('/api/analytics/session/start/');
      this.sessionId = response.data.session_id;
      this.isTracking = true;
      
      // Update activity every 30 seconds
      this.activityInterval = setInterval(() => {
        this.updateActivity();
      }, 30000);
      
      // Track page visibility changes
      document.addEventListener('visibilitychange', this.handleVisibilityChange.bind(this));
      
      // Track before page unload
      window.addEventListener('beforeunload', this.endSession.bind(this));
      
      console.log('Session tracking started:', this.sessionId);
      
      // Track initial page visit
      await this.trackPageVisit(window.location.pathname);
    } catch (error) {
      console.error('Failed to start session tracking:', error);
    }
  }

  async updateActivity() {
    try {
      if (!this.isTracking) return;
      
      await apiService.post('/api/analytics/session/activity/');
      
      // Also track page visit
      await this.trackPageVisit(window.location.pathname);
    } catch (error) {
      console.error('Failed to update activity:', error);
    }
  }

  async trackPageVisit(pagePath) {
    try {
      await apiService.post('/api/analytics/track-page-visit/', {
        page_path: pagePath
      });
    } catch (error) {
      console.error('Failed to track page visit:', error);
    }
  }

  async endSession() {
    try {
      if (!this.isTracking) return;
      
      this.isTracking = false;
      
      if (this.activityInterval) {
        clearInterval(this.activityInterval);
        this.activityInterval = null;
      }
      
      const response = await apiService.post('/api/analytics/session/end/');
      console.log('Session ended:', response.data);
      
      // Remove event listeners
      document.removeEventListener('visibilitychange', this.handleVisibilityChange.bind(this));
      window.removeEventListener('beforeunload', this.endSession.bind(this));
      
    } catch (error) {
      console.error('Failed to end session:', error);
    }
  }

  handleVisibilityChange() {
    if (document.hidden) {
      // Page is hidden, pause tracking
      if (this.activityInterval) {
        clearInterval(this.activityInterval);
        this.activityInterval = null;
      }
    } else {
      // Page is visible, resume tracking
      if (this.isTracking && !this.activityInterval) {
        this.activityInterval = setInterval(() => {
          this.updateActivity();
        }, 30000);
        this.updateActivity(); // Update immediately
      }
    }
  }

  async getSessionStats() {
    try {
      const response = await apiService.get('/api/analytics/session/stats/');
      return response.data;
    } catch (error) {
      console.error('Failed to get session stats:', error);
      return null;
    }
  }
}

// Create singleton instance
const sessionTracker = new SessionTracker();

export default sessionTracker;