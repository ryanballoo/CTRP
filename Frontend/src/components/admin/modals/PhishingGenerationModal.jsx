import React, { useState, useEffect } from 'react';
import Modal from '../../common/Modal';
import phishingService from '../../../services/phishingService';
import { 
  EnvelopeIcon, 
  SparklesIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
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

  const departments = [
    'All Departments',
    'Human Resources',
    'Finance',
    'Engineering',
    'Sales',
    'Marketing',
    'Operations',
    'Information Technology',
    'Legal',
    'Executive'
  ];

  // Initialize component
  useEffect(() => {
    if (isOpen) {
      checkAPIHealth();
      loadPromptTemplates();
    }
  }, [isOpen]);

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

  // Step navigation
  const nextStep = () => setCurrentStep(prev => Math.min(prev + 1, 3));
  const prevStep = () => setCurrentStep(prev => Math.max(prev - 1, 1));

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
        if (onLaunch) {
          onLaunch(generationResult); // Pass the original generation result to refresh the list
        }
        onClose();
      } else {
        alert(`Failed to save email: ${result.message || 'Unknown error'}`);
      }
    } catch (error) {
      console.error('Error saving email:', error);
      alert('Failed to save email');
    } finally {
      setIsLoading(false);
    }
  };

  // Main actions
  const handleGenerateEmail = async () => {
    if (!apiHealthy) {
      alert('Phishing API is not available. Please check system status.');
      return;
    }

    setIsLoading(true);
    try {
      const result = await phishingService.generatePhishingEmail(generationParams);
      
      if (result.success) {
        console.log('Generation result:', result.data); // Debug log
        setGenerationResult(result.data);
        nextStep();
      } else {
        alert(`Generation failed: ${result.error?.detail || result.message}`);
      }
    } catch (error) {
      console.error('Generation error:', error);
      alert('Failed to generate phishing email. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleLaunchSimulation = async () => {
    if (!generationResult) {
      alert('No email generated to launch');
      return;
    }

    setIsLoading(true);
    try {
      const launchData = {
        simulationId: generationResult.simulation_id,
        ...launchParams,
        scheduleDateTime: launchParams.scheduleType === 'scheduled' 
          ? `${launchParams.scheduleDate} ${launchParams.scheduleTime}`
          : null
      };

      const result = await phishingService.launchSimulation(launchData);
      
      if (result.success) {
        onLaunch && onLaunch(result.data);
        handleClose();
      } else {
        alert(`Launch failed: ${result.error?.detail || result.message}`);
      }
    } catch (error) {
      console.error('Launch error:', error);
      alert('Failed to launch simulation. Please try again.');
    } finally {
      setIsLoading(false);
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

      {/* Industry Context */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          Industry Context
        </label>
        <select
          value={generationParams.industry}
          onChange={(e) => handleGenerationParamChange('industry', e.target.value)}
          className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          {industries.map(industry => (
            <option key={industry.value} value={industry.value}>
              {industry.label}
            </option>
          ))}
        </select>
      </div>

      {/* Company Name */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          Target Company Name
        </label>
        <input
          type="text"
          value={generationParams.company_name}
          onChange={(e) => handleGenerationParamChange('company_name', e.target.value)}
          className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Company name for context"
        />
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
                    generationResult.sanitization_report.risk_level === 'LOW' 
                      ? 'text-green-400 bg-green-500 bg-opacity-10'
                      : generationResult.sanitization_report.risk_level === 'MEDIUM'
                      ? 'text-yellow-400 bg-yellow-500 bg-opacity-10'
                      : 'text-red-400 bg-red-500 bg-opacity-10'
                  }`}>
                    Risk Level: {generationResult.sanitization_report.risk_level}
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
      {/* Target Selection */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          <UsersIcon className="w-4 h-4 inline mr-2" />
          Target Groups
        </label>
        <select
          value={launchParams.targetGroups[0]}
          onChange={(e) => handleLaunchParamChange('targetGroups', [e.target.value])}
          className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          {departments.map(dept => (
            <option key={dept} value={dept}>
              {dept === 'All Departments' ? '🌐 ' + dept : dept}
            </option>
          ))}
        </select>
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
        <button
          type="button"
          onClick={handleLaunchSimulation}
          disabled={isLoading}
          className="px-6 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? (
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