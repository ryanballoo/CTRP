import React, { useState, useEffect, useCallback } from 'react';
import Modal from '../../common/Modal';
import phishingService from '../../../services/phishingService';
import { toast } from 'react-hot-toast';
import { 
  EnvelopeIcon, 
  SparklesIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  CheckIcon,
  UsersIcon,
  Cog6ToothIcon
} from '@heroicons/react/24/outline';

const PhishingGenerationModal = ({ isOpen, onClose, onLaunch }) => {
  // State management
  const [currentStep, setCurrentStep] = useState(1);
  const [isLoading, setIsLoading] = useState(false);
  const [apiHealthy, setApiHealthy] = useState(null);
  const [generationResult, setGenerationResult] = useState(null);
  const [promptTemplates, setPromptTemplates] = useState([]);
  
  // Edit functionality state
  const [isEditingPreview, setIsEditingPreview] = useState(false);
  const [editedContent, setEditedContent] = useState({
    subject: '',
    body: ''
  });
  const [isSavingDraft, setIsSavingDraft] = useState(false);
  const [isLaunching, setIsLaunching] = useState(false);

  // Form data
  const [generationParams, setGenerationParams] = useState({
    prompt_type: 'template',
    industry: 'technology',
    urgency_level: 'medium',
    company_name: 'CyberNest Corp',
    template_id: '',
    custom_prompt: ''
  });

  const [launchParams, setLaunchParams] = useState({
    targetType: 'department',
    targetGroups: ['All Departments'],
    scheduleType: 'immediate',
    scheduleDate: '',
    scheduleTime: '',
    description: ''
  });

  // Dynamic departments state
  const [departments, setDepartments] = useState(['All Departments']);
  
  // Step 3 targeting state
  const [selectedDepartment, setSelectedDepartment] = useState('');
  const [departmentUsers, setDepartmentUsers] = useState([]);
  const [selectedUsers, setSelectedUsers] = useState([]);
  const [loadingUsers, setLoadingUsers] = useState(false);
  const [userRiskFilter, setUserRiskFilter] = useState('all');
  const [selectAllUsers, setSelectAllUsers] = useState(false);

  // Configuration options
  const industries = [
    { value: 'technology', label: 'Technology & IT' },
    { value: 'finance', label: 'Financial Services' },
    { value: 'healthcare', label: 'Healthcare' },
    { value: 'education', label: 'Education' },
    { value: 'retail', label: 'Retail & E-commerce' },
    { value: 'manufacturing', label: 'Manufacturing' },
    { value: 'government', label: 'Government' },
    { value: 'consulting', label: 'Professional Services' }
  ];

  const urgencyLevels = [
    { value: 'low', label: 'Low Urgency', description: 'Subtle, informational tone', color: 'text-green-400' },
    { value: 'medium', label: 'Medium Urgency', description: 'Moderate pressure, time-sensitive', color: 'text-yellow-400' },
    { value: 'high', label: 'High Urgency', description: 'Immediate action required', color: 'text-red-400' }
  ];

  const checkAPIHealth = async () => {
    const result = await phishingService.testConnection();
    setApiHealthy(result.success);
  };

  const loadPromptTemplates = async () => {
    const result = await phishingService.getPromptTemplates();
    if (result.success) {
      // Handle the actual backend response structure
      if (result.data.templates && typeof result.data.templates === 'object' && !Array.isArray(result.data.templates)) {
        // Backend returns object with departments, attack_vectors, etc.
        // Convert to array format that the component expects
        const templateArray = [
          {
            id: 'urgent_action',
            name: 'Urgent Action Required',
            description: 'Creates urgency-based phishing emails',
            category: 'urgency'
          },
          {
            id: 'it_support', 
            name: 'IT Support Request',
            description: 'IT department impersonation emails',
            category: 'authority'
          },
          {
            id: 'financial_alert',
            name: 'Financial Alert',
            description: 'Financial security concern emails',
            category: 'financial'
          },
          {
            id: 'hr_notice',
            name: 'HR Notice',
            description: 'HR department policy updates',
            category: 'authority'
          },
          {
            id: 'delivery_notification',
            name: 'Delivery Notification',
            description: 'Package delivery notifications',
            category: 'logistics'
          }
        ];
        setPromptTemplates(templateArray);
        if (templateArray.length > 0) {
          setGenerationParams(prev => ({
            ...prev,
            template_id: templateArray[0].id
          }));
        }
      } else if (Array.isArray(result.data.templates)) {
        // Fallback array format
        setPromptTemplates(result.data.templates || []);
        if (result.data.templates && result.data.templates.length > 0) {
          setGenerationParams(prev => ({
            ...prev,
            template_id: result.data.templates[0].id
          }));
        }
      } else {
        // Default fallback
        setPromptTemplates([]);
      }
    } else {
      // Set empty array on failure
      setPromptTemplates([]);
    }
  };

  const loadDepartmentsFromAPI = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('/api/users/departments/', {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        const departmentsList = data.departments || [];
        const departmentNames = departmentsList.map(dept => dept.name || dept.id || dept);
        console.log('PhishingModal: Loaded departments from API:', departmentNames);
        setDepartments(['All Departments', ...departmentNames]);
      } else {
        console.error('PhishingModal: Failed to load departments from API:', response.status);
        setDepartments(['All Departments']); // Fallback to just All Departments
      }
    } catch (error) {
      console.error('PhishingModal: Error loading departments from API:', error);
      setDepartments(['All Departments']); // Fallback to just All Departments
    }
  };

  const loadOrganizationInfo = useCallback(async () => {
    try {
      const result = await phishingService.getOrganizationInfo();
      if (result.success && result.data) {
        const { organization_name, industry, departments: orgDepartments } = result.data;
        
        // Auto-fill organization info
        if (organization_name) {
          setGenerationParams(prev => ({
            ...prev,
            company_name: organization_name
          }));
        }
        
        // Auto-select industry if it matches one of our options
        if (industry) {
          const industryMapping = {
            'technology': 'technology',
            'financial': 'finance',
            'healthcare': 'healthcare',
            'education': 'education',
            'retail': 'retail',
            'manufacturing': 'manufacturing',
            'government': 'government',
            'consulting': 'consulting'
          };
          
          const mappedIndustry = industryMapping[industry.toLowerCase()];
          if (mappedIndustry) {
            setGenerationParams(prev => ({
              ...prev,
              industry: mappedIndustry
            }));
          }
        }

        // Update departments list with organization-specific departments
        if (orgDepartments && orgDepartments.length > 0) {
          console.log('PhishingModal: Updating departments with org data:', orgDepartments);
          setDepartments(['All Departments', ...orgDepartments]);
        } else {
          console.log('PhishingModal: No departments found in org response, fetching from API');
          await loadDepartmentsFromAPI();
        }
      }
    } catch (error) {
      console.error('Failed to load organization info:', error);
      // Load departments from API as fallback
      console.log('PhishingModal: Loading departments from API as fallback');
      await loadDepartmentsFromAPI();
    }
  }, []); // Empty dependency array since this function doesn't depend on any props or state

  // Initialize component
  useEffect(() => {
    if (isOpen) {
      checkAPIHealth();
      loadPromptTemplates();
      loadOrganizationInfo();
    }
  }, [isOpen, loadOrganizationInfo]);

  // Step navigation
  const nextStep = () => setCurrentStep(prev => Math.min(prev + 1, 3));
  const prevStep = () => setCurrentStep(prev => Math.max(prev - 1, 1));

  const handleSaveDraft = async (event, customMessage = null) => {
    // Prevent any form submission or event bubbling
    if (event && typeof event.preventDefault === 'function') {
      event.preventDefault();
      event.stopPropagation();
    }
    
    console.log('🔵 Save Draft button clicked - starting save operation');
    
    // Prevent duplicate saves
    if (isSavingDraft) {
      console.log('⏳ Draft save already in progress, ignoring duplicate request');
      return;
    }
    
    try {
      // Only set isSavingDraft, NOT isLoading (to avoid affecting Launch button)
      setIsSavingDraft(true);
      
      if (!generationResult) {
        console.log('❌ No generation result found for draft save');
        toast.error('No content generated to save as draft');
        return;
      }

      console.log('📝 Preparing draft data:', {
        params: generationParams,
        launchParams: launchParams,
        hasContent: !!generationResult
      });

      // Get the current content - check if user has made edits
      const hasEdits = editedContent.subject || editedContent.body;
      const currentContent = hasEdits 
        ? {
            ...generationResult,
            subject: editedContent.subject || generationResult?.subject || generationResult?.generated_content?.subject || '',
            body: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || '',
            content: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || '',
            generated_content: {
              ...generationResult?.generated_content,
              subject: editedContent.subject || generationResult?.subject || generationResult?.generated_content?.subject || '',
              body: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || ''
            }
          }
        : generationResult;

      console.log('📝 Using content for draft:', {
        isEditing: isEditingPreview,
        hasEditedContent: !!(editedContent.subject && editedContent.body),
        currentContent
      });

      // Prepare draft data
      const draftData = {
        ...generationParams,
        generatedContent: currentContent,
        launchParams: launchParams,
        status: 'DRAFT',
        created_at: new Date().toISOString()
      };

      console.log('📤 Sending draft save request...');
      
      const requestPayload = {
        ...draftData,
        save_as_draft: true,
        simulation_id: generationResult.simulation_id // Pass existing simulation ID for updates
      };
      
      console.log('📄 Full request payload:', requestPayload);
      console.log('📄 Generation result keys:', Object.keys(generationResult || {}));
      console.log('📄 Current content keys:', Object.keys(currentContent || {}));
      
      // Use the same phishing service but with draft flag
      const result = await phishingService.generatePhishingEmail(requestPayload);

      console.log('📥 Draft save response:', result);

      if (result.success) {
        console.log('✅ Content saved successfully');
        const message = customMessage || 'Draft saved successfully!';
        toast.success(message);
        // Auto-close modal after short delay
        setTimeout(() => {
          onClose();
        }, 1500);
      } else {
        console.error('❌ Failed to save draft:', result.error);
        toast.error('Failed to save draft. Please try again.');
      }
    } catch (error) {
      console.error('💥 Error saving draft:', error);
      toast.error('Error saving draft. Please try again.');
    } finally {
      setIsSavingDraft(false);
      console.log('🔵 Save Draft operation completed');
    }
  };

  const handleCancel = () => {
    // eslint-disable-next-line no-restricted-globals
    if (confirm('Are you sure you want to cancel? Any unsaved changes will be lost.')) {
      onClose();
    }
  };

  // Step 3 department and user management
  const loadDepartmentUsersForStep3 = async (departmentName) => {
    console.log('🔵 Step3: Loading department users for:', departmentName);
    
    if (!departmentName) {
      console.log('📝 Step3: Clearing users - no department selected');
      setDepartmentUsers([]);
      return;
    }
    
    if (departmentName === 'All Departments') {
      console.log('🌐 Step3: Loading all users from all departments');
      setLoadingUsers(true);
      try {
        const token = localStorage.getItem('access_token') || localStorage.getItem('token');
        console.log('🔐 Step3: Using token for All Departments:', token ? 'Token exists' : 'No token found');
        const response = await fetch('/api/users/employees/', {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        if (!response.ok) {
          throw new Error(`API response not ok: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log('🔍 Step3: Raw API response:', data);
        const allUsers = data.data?.employees || data.employees || [];
        console.log('🔍 Step3: Extracted users array:', allUsers);
        if (allUsers.length > 0) {
          console.log('🔍 Step3: First user sample:', allUsers[0]);
        }
        
        // Transform to match expected format
        const transformedUsers = allUsers.map(user => ({
          user_id: user.userID,
          email: user.email,
          first_name: user.firstName || '',
          last_name: user.lastName || '',
          full_name: `${user.firstName || ''} ${user.lastName || ''}`.trim(),
          department: user.department || 'Unknown',
          risk_level: (user.risk_score >= 70) ? 'HIGH' : (user.risk_score >= 40) ? 'MEDIUM' : 'LOW',
          risk_score: user.risk_score || 0
        }));
        
        console.log('👥 Step3: Setting all users:', transformedUsers);
        console.log('🔍 Step3: Transformed user sample:', transformedUsers[0]);
        setDepartmentUsers(transformedUsers);
      } catch (error) {
        console.error('💥 Step3: Failed to load all users:', error);
        setDepartmentUsers([]);
      } finally {
        setLoadingUsers(false);
      }
      return;
    }
    
    setLoadingUsers(true);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      console.log('🔐 Step3: Using token for department users API:', token ? 'Token exists' : 'No token found');
      
      const apiUrl = `/api/users/departments/${encodeURIComponent(departmentName)}/users/`;
      console.log('📡 Step3: Calling API:', apiUrl);
      
      const response = await fetch(apiUrl, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      console.log('📥 Step3: Department users API response status:', response.status);
      console.log('📥 Step3: Department users API response headers:', response.headers);
      
      if (!response.ok) {
        throw new Error(`API response not ok: ${response.status} ${response.statusText}`);
      }
      
      const data = await response.json();
      console.log('📊 Step3: Department users API data:', data);
      
      const users = data.users || [];
      console.log('👥 Step3: Setting department users:', users);
      console.log('📈 Step3: Number of users found:', users.length);
      
      setDepartmentUsers(users);
    } catch (error) {
      console.error('💥 Step3: Failed to load department users:', error);
      console.error('💥 Step3: Error details:', {
        message: error.message,
        stack: error.stack
      });
      setDepartmentUsers([]);
    } finally {
      setLoadingUsers(false);
      console.log('🔵 Step3: Department users loading completed');
    }
  };

  const handleDepartmentChangeStep3 = (departmentName) => {
    setSelectedDepartment(departmentName);
    setSelectedUsers([]); // Reset selected users
    setSelectAllUsers(false);
    loadDepartmentUsersForStep3(departmentName);
    
    // Update launch params
    setLaunchParams(prev => ({
      ...prev,
      targetGroups: departmentName ? [departmentName] : ['All Departments']
    }));
  };

  const handleUserSelectionStep3 = (userId, selected) => {
    setSelectedUsers(prev => 
      selected 
        ? [...prev, userId]
        : prev.filter(id => id !== userId)
    );
  };

  const getFilteredUsersStep3 = () => {
    console.log('🔍 Filtering users - Current filter:', userRiskFilter);
    console.log('🔍 Department users array:', departmentUsers);
    console.log('🔍 Department users count:', departmentUsers.length);
    if (departmentUsers.length > 0) {
      console.log('🔍 Sample user data:', departmentUsers[0]);
    }
    
    if (userRiskFilter === 'all') return departmentUsers;
    
    const filtered = departmentUsers.filter(user => user.risk_level.toLowerCase() === userRiskFilter.toLowerCase());
    console.log('🔍 Filtered users:', filtered);
    console.log('🔍 Filtered count:', filtered.length);
    
    return filtered;
  };

  const handleSelectAllUsersStep3 = (selectAll) => {
    setSelectAllUsers(selectAll);
    if (selectAll) {
      const filteredUsers = getFilteredUsersStep3();
      setSelectedUsers(filteredUsers.map(user => user.user_id));
    } else {
      setSelectedUsers([]);
    }
  };

  // Form handlers
  const handleGenerationParamChange = (field, value) => {
    setGenerationParams(prev => ({ ...prev, [field]: value }));
  };

  const handleLaunchParamChange = (field, value) => {
    setLaunchParams(prev => ({ ...prev, [field]: value }));
  };

  // Edit handlers
  const handleEditPreview = () => {
    if (!isEditingPreview) {
      // Initialize edit content when entering edit mode
      setEditedContent({
        subject: generationResult?.generated_content?.subject || generationResult?.subject || '',
        body: generationResult?.generated_content?.body || generationResult?.content || generationResult?.body || ''
      });
    }
    setIsEditingPreview(!isEditingPreview);
  };

  const handleSaveEdit = () => {
    // Update the generation result with edited content
    setGenerationResult(prev => ({
      ...prev,
      generated_content: {
        ...prev.generated_content,
        subject: editedContent.subject,
        body: editedContent.body
      },
      // Also update direct properties for backward compatibility
      subject: editedContent.subject,
      content: editedContent.body,
      body: editedContent.body
    }));
    setIsEditingPreview(false);
  };

  const handleContentChange = (field, value) => {
    setEditedContent(prev => ({ ...prev, [field]: value }));
  };

  const handleSaveEmail = async () => {
    if (!generationResult) return;

    setIsLoading(true);
    try {
      // Use existing edit API (no sanitizer) to save the email directly
      const editData = {
        subject: editedContent.subject || generationResult?.generated_content?.subject || generationResult?.subject || '',
        body: editedContent.body || generationResult?.generated_content?.body || generationResult?.content || generationResult?.body || '',
        editReason: 'Direct save from generation modal'
      };

      const result = await phishingService.editPhishingSimulation(generationResult.simulation_id, editData);
      
      if (result.success) {
        // Notify parent component of successful save
        toast.success('Email saved successfully!');
        if (onLaunch) {
          onLaunch(generationResult); // Pass the original generation result to refresh the list
        }
        onClose();
      } else {
        toast.error(`Failed to save email: ${result.message || 'Unknown error'}`);
      }
    } catch (error) {
      console.error('Error saving email:', error);
      toast.error('Failed to save email');
    } finally {
      setIsLoading(false);
    }
  };

  // Main actions
  const handleGenerateEmail = async () => {
    if (!apiHealthy) {
      toast.error('Phishing API is not available. Please check system status.');
      return;
    }

    setIsLoading(true);
    try {
      const result = await phishingService.generatePhishingEmail(generationParams);
      
      if (result.success) {
        console.log('Generation result:', result.data); // Debug log
        setGenerationResult(result.data);
        toast.success('Phishing email generated successfully!');
        nextStep();
      } else {
        toast.error(`Generation failed: ${result.error?.detail || result.message || 'Please try again'}`);
      }
    } catch (error) {
      console.error('Generation error:', error);
      toast.error('Failed to generate phishing email. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleLaunchSimulation = async (event) => {
    // Prevent any form submission or event bubbling
    if (event) {
      event.preventDefault();
      event.stopPropagation();
    }
    
    console.log('🚀 Launch Simulation button clicked - starting launch operation');
    
    if (!generationResult) {
      console.log('❌ No generation result found for launch');
      toast.error('No email generated to launch');
      return;
    }

    console.log('🎯 Preparing launch data:', {
      simulationId: generationResult.simulation_id,
      launchParams: launchParams,
      hasContent: !!generationResult
    });

    setIsLaunching(true);
    try {
      const launchData = {
        simulationId: generationResult.simulation_id,
        ...launchParams,
        scheduleDateTime: launchParams.scheduleType === 'scheduled' 
          ? `${launchParams.scheduleDate} ${launchParams.scheduleTime}`
          : null
      };

      console.log('📤 Sending launch request:', launchData);
      
      // Check if user made edits
      const hasEdits = editedContent.subject || editedContent.body;
      
      // Save edited content first if user made changes
      if (hasEdits) {
        console.log('💾 Saving edited content first...');
        await handleSaveDraft(null, 'Email content updated!'); // Save the edits with custom message
        console.log('✅ Edits saved');
      }
      
      // Then approve the phishing email (this will preserve content but mark as approved)
      console.log('🔑 Approving simulation...');
      const approvalResult = await phishingService.approvePhishingEmail(generationResult.simulation_id);
      
      if (!approvalResult.success) {
        console.error('❌ Failed to approve simulation:', approvalResult.error);
        toast.error(`Failed to approve simulation: ${approvalResult.error?.detail || approvalResult.message || 'Please try again'}`);
        return;
      }
      
      console.log('✅ Simulation approved successfully, proceeding with launch...');
      
      // Update the generation result with edits for VPS integration
      if (hasEdits) {
        const updatedContent = {
          subject: editedContent.subject || generationResult?.subject || generationResult?.generated_content?.subject || '',
          body: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || '',
          content: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || '',
          generated_content: {
            ...generationResult?.generated_content,
            subject: editedContent.subject || generationResult?.subject || generationResult?.generated_content?.subject || '',
            body: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || ''
          }
        };
        
        // Update the generation result with edits for launch
        Object.assign(generationResult, updatedContent);
        console.log('📧 Using edited content for VPS launch');
      }
      
      // Prepare selected users data for VPS integration
      const selectedUsersData = departmentUsers.filter(user => 
        selectedUsers.includes(user.user_id)
      );
      
      console.log('👥 Selected users for VPS campaign:', selectedUsersData.length, 'users');
      
      // Enhanced launch params with VPS integration data
      const vpsLaunchParams = {
        ...launchData,
        selectedUsersData: selectedUsersData,
        targetUsers: selectedUsers // Keep both formats for compatibility
      };
      
      // Prepare email content - use edited version if available
      const emailContentForLaunch = hasEdits ? {
        ...generationResult,
        subject: editedContent.subject || generationResult?.subject || generationResult?.generated_content?.subject || '',
        body: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || '',
        content: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || '',
        generated_content: {
          ...generationResult?.generated_content,
          subject: editedContent.subject || generationResult?.subject || generationResult?.generated_content?.subject || '',
          body: editedContent.body || generationResult?.body || generationResult?.content || generationResult?.generated_content?.body || ''
        }
      } : generationResult;
      
      console.log('📧 Using email content for launch:', {
        hasEdits: hasEdits,
        subject: emailContentForLaunch.generated_content?.subject || emailContentForLaunch.subject,
        bodyLength: (emailContentForLaunch.generated_content?.body || emailContentForLaunch.body || '').length
      });
      
      // Pass both parameters to trigger VPS integration
      const result = await phishingService.launchSimulation(vpsLaunchParams, emailContentForLaunch);
      
      console.log('📥 Launch response:', result);
      
      if (result.success) {
        console.log('✅ Simulation launched successfully');
        toast.success('Simulation launched successfully!');
        onLaunch && onLaunch(result.data);
        handleClose();
      } else {
        console.error('❌ Launch failed:', result.error);
        toast.error(`Launch failed: ${result.error?.detail || result.message || 'Please try again'}`);
      }
    } catch (error) {
      console.error('💥 Launch error:', error);
      toast.error('Failed to launch simulation. Please try again.');
    } finally {
      setIsLaunching(false);
      console.log('🚀 Launch Simulation operation completed');
    }
  };

  const handleClose = () => {
    setCurrentStep(1);
    setGenerationResult(null);
    setGenerationParams({
      prompt_type: 'template',
      industry: 'technology',
      urgency_level: 'medium',
      company_name: 'CyberNest Corp',
      template_id: promptTemplates[0]?.id || '',
      custom_prompt: ''
    });
    setLaunchParams({
      targetType: 'department',
      targetGroups: ['All Departments'],
      scheduleType: 'immediate',
      scheduleDate: '',
      scheduleTime: '',
      description: ''
    });
    onClose();
  };

  // Render step content
  const renderStep1 = () => (
    <div className="space-y-6">
      {/* API Health Status */}
      <div className={`p-4 rounded-lg border-2 ${
        apiHealthy === null ? 'border-gray-600 bg-gray-700' :
        apiHealthy ? 'border-green-500 bg-green-500 bg-opacity-10' :
        'border-red-500 bg-red-500 bg-opacity-10'
      }`}>
        <div className="flex items-center space-x-3">
          {apiHealthy === null ? (
            <Cog6ToothIcon className="w-5 h-5 text-gray-400 animate-spin" />
          ) : apiHealthy ? (
            <CheckCircleIcon className="w-5 h-5 text-green-400" />
          ) : (
            <ExclamationTriangleIcon className="w-5 h-5 text-red-400" />
          )}
          <div>
            <p className="text-white font-medium">
              {apiHealthy === null ? 'Checking AI System...' :
               apiHealthy ? 'LLaMA 3 AI System Ready' :
               'AI System Unavailable'}
            </p>
            <p className="text-sm text-gray-400">
              {apiHealthy === null ? 'Testing connection to phishing generation API...' :
               apiHealthy ? 'Connected to LLaMA 3 via Ollama for email generation' :
               'Cannot connect to AI backend. Check system status.'}
            </p>
          </div>
        </div>
      </div>

      {/* Prompt Type Selection */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-4">
          Generation Method
        </label>
        <div className="grid grid-cols-1 gap-3">
          <div
            className={`cursor-pointer rounded-lg p-4 border-2 transition-all ${
              generationParams.prompt_type === 'template'
                ? 'border-blue-500 bg-blue-500 bg-opacity-10'
                : 'border-gray-600 hover:border-gray-500'
            }`}
            onClick={() => handleGenerationParamChange('prompt_type', 'template')}
          >
            <div className="flex items-center space-x-3">
              <SparklesIcon className="w-6 h-6 text-blue-400" />
              <div className="flex-1">
                <h4 className="text-white font-medium">Template-Based</h4>
                <p className="text-gray-400 text-sm">Use pre-designed phishing scenarios</p>
              </div>
            </div>
          </div>

          <div
            className={`cursor-pointer rounded-lg p-4 border-2 transition-all ${
              generationParams.prompt_type === 'custom'
                ? 'border-blue-500 bg-blue-500 bg-opacity-10'
                : 'border-gray-600 hover:border-gray-500'
            }`}
            onClick={() => handleGenerationParamChange('prompt_type', 'custom')}
          >
            <div className="flex items-center space-x-3">
              <Cog6ToothIcon className="w-6 h-6 text-purple-400" />
              <div className="flex-1">
                <h4 className="text-white font-medium">Custom Prompt</h4>
                <p className="text-gray-400 text-sm">Create your own generation instructions</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Template Selection (if template mode) */}
      {generationParams.prompt_type === 'template' && (
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Email Template
          </label>
          <select
            value={generationParams.template_id}
            onChange={(e) => handleGenerationParamChange('template_id', e.target.value)}
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {Array.isArray(promptTemplates) && promptTemplates.map(template => (
              <option key={template.id} value={template.id}>
                {template.name} - {template.description}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Custom Prompt (if custom mode) */}
      {generationParams.prompt_type === 'custom' && (
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Custom Generation Instructions
          </label>
          <textarea
            value={generationParams.custom_prompt}
            onChange={(e) => handleGenerationParamChange('custom_prompt', e.target.value)}
            placeholder="Describe the type of phishing email you want to generate..."
            rows={4}
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>
      )}

      {/* Industry Context - Auto-filled from organization */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          Industry Context
          <span className="text-xs text-blue-400 ml-2">(From organization profile)</span>
        </label>
        <div className="w-full bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-gray-300">
          {industries.find(ind => ind.value === generationParams.industry)?.label || 'Technology & IT'}
        </div>
        <p className="text-xs text-gray-400 mt-1">
          Industry context is automatically set from your organization profile.
        </p>
      </div>

      {/* Company Name - Auto-filled from organization */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          Target Company Name
          <span className="text-xs text-blue-400 ml-2">(From organization profile)</span>
        </label>
        <div className="w-full bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-gray-300">
          {generationParams.company_name || 'Loading organization name...'}
        </div>
        <p className="text-xs text-gray-400 mt-1">
          Company name is automatically set from your organization profile.
        </p>
      </div>

      {/* Urgency Level */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          Urgency Level
        </label>
        <div className="grid grid-cols-1 gap-2">
          {urgencyLevels.map(level => (
            <label key={level.value} className="flex items-center space-x-3 cursor-pointer">
              <input
                type="radio"
                name="urgency_level"
                value={level.value}
                checked={generationParams.urgency_level === level.value}
                onChange={(e) => handleGenerationParamChange('urgency_level', e.target.value)}
                className="text-blue-500"
              />
              <div className="flex-1">
                <span className={`font-medium ${level.color}`}>{level.label}</span>
                <p className="text-sm text-gray-400">{level.description}</p>
              </div>
            </label>
          ))}
        </div>
      </div>
    </div>
  );

  const renderStep2 = () => (
    <div className="space-y-6">
      {generationResult ? (
        <>
          {/* Generation Success */}
          <div className="p-4 bg-green-500 bg-opacity-10 border border-green-500 rounded-lg">
            <div className="flex items-center space-x-3">
              <CheckCircleIcon className="w-5 h-5 text-green-400" />
              <div>
                <p className="text-green-400 font-medium">Email Generated Successfully!</p>
                <p className="text-sm text-gray-300">
                  Simulation ID: {generationResult.simulation_id}
                </p>
              </div>
            </div>
          </div>

          {/* Generated Email Preview */}
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-600">
            <div className="flex items-center justify-between mb-3">
              <h4 className="text-white font-medium flex items-center">
                <EnvelopeIcon className="w-4 h-4 mr-2" />
                Generated Email Preview
              </h4>
              <div className="flex space-x-2">
                <button
                  onClick={handleEditPreview}
                  className={`px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${
                    isEditingPreview 
                      ? 'bg-red-100 bg-opacity-20 text-red-400 hover:bg-red-100 hover:bg-opacity-30' 
                      : 'bg-blue-100 bg-opacity-20 text-blue-400 hover:bg-blue-100 hover:bg-opacity-30'
                  }`}
                >
                  {isEditingPreview ? 'Cancel Edit' : 'Edit Content'}
                </button>
                
                {isEditingPreview && (
                  <button
                    onClick={handleSaveEdit}
                    className="px-3 py-1.5 text-sm font-medium rounded-md bg-green-100 bg-opacity-20 text-green-400 hover:bg-green-100 hover:bg-opacity-30 transition-colors"
                  >
                    Save Changes
                  </button>
                )}
              </div>
            </div>
            
            <div className="space-y-3">
              <div>
                <label className="text-xs text-gray-400">Subject:</label>
                {isEditingPreview ? (
                  <input
                    type="text"
                    value={editedContent.subject}
                    onChange={(e) => handleContentChange('subject', e.target.value)}
                    className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="Enter email subject..."
                  />
                ) : (
                  <p className="text-white bg-gray-700 p-2 rounded text-sm">
                    {generationResult?.generated_content?.subject || generationResult?.subject || 'No subject available'}
                  </p>
                )}
              </div>
              
              <div>
                <label className="text-xs text-gray-400">Content:</label>
                {isEditingPreview ? (
                  <textarea
                    value={editedContent.body}
                    onChange={(e) => handleContentChange('body', e.target.value)}
                    rows={12}
                    className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-vertical"
                    placeholder="Enter email content..."
                  />
                ) : (
                  <div className="text-white bg-gray-700 p-3 rounded text-sm max-h-40 overflow-y-auto whitespace-pre-wrap">
                    {generationResult?.generated_content?.body || generationResult?.content || generationResult?.body || 'No content available'}
                  </div>
                )}
              </div>

              {generationResult.sanitization_report && (
                <div>
                  <label className="text-xs text-gray-400">Safety Report:</label>
                  <p className={`text-sm p-2 rounded ${
                    generationResult.sanitization_report.urgency_level === 'LOW' 
                      ? 'text-green-400 bg-green-500 bg-opacity-10'
                      : generationResult.sanitization_report.urgency_level === 'MEDIUM'
                      ? 'text-yellow-400 bg-yellow-500 bg-opacity-10'
                      : 'text-red-400 bg-red-500 bg-opacity-10'
                  }`}>
                    Urgency Level: {generationResult.sanitization_report.urgency_level}
                    {generationResult.sanitization_report.changes_made?.length > 0 && (
                      <span className="block text-xs mt-1">
                        {generationResult.sanitization_report.changes_made.length} safety modifications applied
                      </span>
                    )}
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-between">
            <button
              type="button"
              onClick={() => setCurrentStep(1)}
              className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
            >
              ← Generate Different Email
            </button>
            
            <div className="flex space-x-3">
              <button
                type="button"
                onClick={handleSaveEmail}
                disabled={isLoading}
                className="px-6 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50"
              >
                {isLoading ? 'Saving...' : 'Save Email'}
              </button>
              
              <button
                type="button"
                onClick={nextStep}
                className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
              >
                Proceed to Launch →
              </button>
            </div>
          </div>
        </>
      ) : (
        <div className="text-center py-8">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-blue-500 border-t-transparent mx-auto mb-4"></div>
          <p className="text-white font-medium">Generating Phishing Email...</p>
          <p className="text-gray-400 text-sm mt-2">
            LLaMA 3 is crafting your simulation email. This may take 30-60 seconds.
          </p>
        </div>
      )}
    </div>
  );

  const renderStep3 = () => (
    <div className="space-y-6">
      {/* Enhanced Target Selection */}
      <div className="space-y-4">
        <label className="block text-sm font-medium text-gray-300 mb-3">
          <UsersIcon className="w-4 h-4 inline mr-2" />
          Target Selection
        </label>

        {/* Department Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-2">
            Department
          </label>
          <select
            value={selectedDepartment}
            onChange={(e) => handleDepartmentChangeStep3(e.target.value)}
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Select a department...</option>
            {departments.map(dept => (
              <option key={dept} value={dept}>
                {dept}
              </option>
            ))}
          </select>
        </div>

        {/* Individual User Selection */}
        {selectedDepartment && (
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <label className="text-sm font-medium text-gray-400">
                {selectedDepartment === 'All Departments' 
                  ? 'Select Target Users (All Departments)' 
                  : `Select Target Users from ${selectedDepartment}`
                }
              </label>
              {departmentUsers.length > 0 && (
                <div className="flex items-center space-x-4">
                  {/* Risk Filter */}
                  <select
                    value={userRiskFilter}
                    onChange={(e) => setUserRiskFilter(e.target.value)}
                    className="bg-gray-700 border border-gray-600 rounded px-2 py-1 text-sm text-white"
                  >
                    <option value="all">All Risk Levels</option>
                    <option value="high">High Risk Only</option>
                    <option value="medium">Medium Risk Only</option>
                    <option value="low">Low Risk Only</option>
                  </select>
                  
                  {/* Select All */}
                  <label className="flex items-center space-x-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={selectAllUsers}
                      onChange={(e) => handleSelectAllUsersStep3(e.target.checked)}
                      className="text-blue-500"
                    />
                    <span className="text-sm text-gray-400">Select All</span>
                  </label>
                </div>
              )}
            </div>

            {loadingUsers ? (
              <div className="text-center py-4">
                <div className="animate-spin rounded-full h-6 w-6 border-2 border-blue-500 border-t-transparent mx-auto mb-2"></div>
                <p className="text-gray-400 text-sm">Loading users...</p>
              </div>
            ) : (
              <div className="max-h-48 overflow-y-auto space-y-2 bg-gray-800 rounded-lg p-3">
                {getFilteredUsersStep3().map(user => (
                  <label
                    key={user.user_id}
                    className="flex items-center justify-between p-2 bg-gray-700 rounded border border-gray-600 cursor-pointer hover:bg-gray-650"
                  >
                    <div className="flex items-center space-x-3">
                      <input
                        type="checkbox"
                        checked={selectedUsers.includes(user.user_id)}
                        onChange={(e) => handleUserSelectionStep3(user.user_id, e.target.checked)}
                        className="text-blue-500"
                      />
                      <div>
                        <div className="text-white text-sm">{user.full_name}</div>
                        <div className="text-gray-400 text-xs">{user.email}</div>
                        {selectedDepartment === 'All Departments' && (
                          <div className="text-blue-400 text-xs">{user.department}</div>
                        )}
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className={`px-2 py-1 rounded text-xs font-medium ${
                        user.risk_level === 'HIGH' ? 'bg-red-600 text-white' :
                        user.risk_level === 'MEDIUM' ? 'bg-yellow-600 text-white' :
                        'bg-green-600 text-white'
                      }`}>
                        {user.risk_level}
                      </span>
                      <span className="text-gray-400 text-xs">
                        {Math.round(user.risk_score)}%
                      </span>
                    </div>
                  </label>
                ))}
              </div>
            )}

            {getFilteredUsersStep3().length === 0 && !loadingUsers && (
              <div className="text-center py-4 text-gray-400">
                No users found in this department with selected risk filter
              </div>
            )}

            {/* Selected Count */}
            {selectedUsers.length > 0 && (
              <div className="mt-2 p-2 bg-blue-900/50 border border-blue-700 rounded">
                <p className="text-blue-300 text-sm">
                  <CheckIcon className="w-4 h-4 inline mr-1" />
                  {selectedUsers.length} user{selectedUsers.length !== 1 ? 's' : ''} selected for simulation
                </p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Schedule Type */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          <ClockIcon className="w-4 h-4 inline mr-2" />
          Launch Schedule
        </label>
        <div className="space-y-3">
          <label className="flex items-center space-x-3 cursor-pointer">
            <input
              type="radio"
              name="scheduleType"
              value="immediate"
              checked={launchParams.scheduleType === 'immediate'}
              onChange={(e) => handleLaunchParamChange('scheduleType', e.target.value)}
              className="text-blue-500"
            />
            <span className="text-white">Launch Immediately</span>
          </label>
          <label className="flex items-center space-x-3 cursor-pointer">
            <input
              type="radio"
              name="scheduleType"
              value="scheduled"
              checked={launchParams.scheduleType === 'scheduled'}
              onChange={(e) => handleLaunchParamChange('scheduleType', e.target.value)}
              className="text-blue-500"
            />
            <span className="text-white">Schedule for Later</span>
          </label>
        </div>

        {launchParams.scheduleType === 'scheduled' && (
          <div className="mt-4 grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-gray-400 mb-1">Date</label>
              <input
                type="date"
                value={launchParams.scheduleDate}
                onChange={(e) => handleLaunchParamChange('scheduleDate', e.target.value)}
                className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-xs text-gray-400 mb-1">Time</label>
              <input
                type="time"
                value={launchParams.scheduleTime}
                onChange={(e) => handleLaunchParamChange('scheduleTime', e.target.value)}
                className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
          </div>
        )}
      </div>

      {/* Description */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          Campaign Description (Optional)
        </label>
        <textarea
          value={launchParams.description}
          onChange={(e) => handleLaunchParamChange('description', e.target.value)}
          placeholder="Add notes about this simulation campaign..."
          rows={3}
          className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>

      {/* Action Buttons */}
      <div className="flex justify-between pt-4 border-t border-gray-700">
        <button
          type="button"
          onClick={prevStep}
          className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
        >
          ← Back to Preview
        </button>
        
        <div className="flex space-x-3">
          <button
            type="button"
            onClick={handleCancel}
            className="px-4 py-2 text-gray-400 hover:text-white border border-gray-600 rounded-lg transition-colors"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={(e) => handleSaveDraft(e)}
            disabled={isSavingDraft || !generationResult}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isSavingDraft ? (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                <span>Saving...</span>
              </div>
            ) : (
              'Save Draft'
            )}
          </button>
          <button
            type="button"
            onClick={(e) => handleLaunchSimulation(e)}
            disabled={isLaunching || isSavingDraft}
            className="px-6 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLaunching ? (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                <span>Launching...</span>
              </div>
            ) : (
              'Launch Simulation'
            )}
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <Modal
      isOpen={isOpen}
      onClose={handleClose}
      title={
        <div className="flex items-center space-x-2">
          <SparklesIcon className="w-5 h-5 text-blue-400" />
          <span>AI-Powered Phishing Simulation</span>
        </div>
      }
      size="lg"
    >
      <div className="space-y-6">
        {/* Step Indicator */}
        <div className="flex items-center justify-center space-x-4">
          {[1, 2, 3].map(step => (
            <div key={step} className="flex items-center">
              <div className={`
                w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium
                ${currentStep >= step 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-700 text-gray-400'
                }
              `}>
                {step}
              </div>
              {step < 3 && (
                <div className={`w-12 h-0.5 ml-2 ${
                  currentStep > step ? 'bg-blue-600' : 'bg-gray-700'
                }`} />
              )}
            </div>
          ))}
        </div>

        {/* Step Titles */}
        <div className="text-center">
          <h3 className="text-lg font-medium text-white">
            {currentStep === 1 && 'Configure AI Generation'}
            {currentStep === 2 && 'Review Generated Email'}
            {currentStep === 3 && 'Launch Configuration'}
          </h3>
          <p className="text-sm text-gray-400 mt-1">
            {currentStep === 1 && 'Set parameters for LLaMA 3 email generation'}
            {currentStep === 2 && 'Preview and validate the generated phishing email'}
            {currentStep === 3 && 'Configure targets and launch timing'}
          </p>
        </div>

        {/* Step Content */}
        {currentStep === 1 && (
          <div>
            {renderStep1()}
            <div className="flex justify-end pt-4 border-t border-gray-700 mt-6">
              <button
                type="button"
                onClick={handleClose}
                className="px-4 py-2 text-gray-400 hover:text-white transition-colors mr-4"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleGenerateEmail}
                disabled={isLoading || !apiHealthy}
                className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isLoading ? (
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Generating...</span>
                  </div>
                ) : (
                  'Generate Email'
                )}
              </button>
            </div>
          </div>
        )}
        {currentStep === 2 && renderStep2()}
        {currentStep === 3 && renderStep3()}
      </div>
    </Modal>
  );
};

export default PhishingGenerationModal;