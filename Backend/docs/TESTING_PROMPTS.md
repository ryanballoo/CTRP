# 🎯 **Example Prompts for Testing Marketing Template System**

## **Prompt 1: Product Promotion Campaign (Recommended)**

```
Create a phishing simulation campaign targeting employees who enjoy online shopping. Use a product promotion email about a flash sale on productivity software.

Target Details:
- Campaign Name: "Black Friday Productivity Sale Simulation"
- Template Type: Product Promotion
- Target Department: Marketing, Sales
- Subject: "Limited Time: 60% OFF Premium Productivity Suite"
- Content Focus: Urgency-driven sale with discount countdown, social proof, and shopping benefits
- Call-to-Action: "Shop Now" button leading to credential capture

Email Content:
Subject: 🔥 FLASH SALE: 60% OFF Premium Productivity Suite - 24 Hours Only!

Body:
Hey there!

Our biggest sale of the year is here! For the next 24 hours only, get 60% OFF our complete Premium Productivity Suite.

🚀 What's Included:
• Advanced task management tools
• Team collaboration dashboard  
• AI-powered productivity insights
• Priority customer support
• Mobile app with offline sync

Join over 15,000 satisfied customers who have boosted their productivity by 300%! This exclusive pricing won't last long.

Ready to transform your workflow? 

Click below to secure your discount before it expires!

[Shop Now - 60% OFF]

This email should automatically:
1. Detect as "product_promotion" template type
2. Use "tasktify_marketing" sender profile  
3. Generate professional HTML with Tasktify branding
4. Include tracking pixels and conversion analytics
5. Send via VPS with marketing campaign classification
```

## **Prompt 2: Service Marketing Campaign**

```
Create a service marketing phishing simulation for a premium consultation offer.

Campaign Details:
- Template: Service Marketing
- Target: Business decision makers
- Subject: "Complimentary Business Transformation Consultation"
- Content: Premium service positioning with exclusivity appeal

Email Content:
Subject: Exclusive Invitation: Free Premium Business Consultation (VIP Only)

Body:
As one of our valued professional network members, you're invited to book a complimentary business transformation consultation with our expert team.

Our premium consultation includes:
• Comprehensive workflow analysis
• Personalized productivity recommendations  
• Strategic implementation roadmap
• 6-month success tracking plan
• Priority access to new features

This exclusive service is typically valued at $500, but it's completely complimentary for our VIP network.

Our calendar fills up quickly - only 5 consultation spots remaining this month.

Book your premium consultation now and discover your business transformation potential.

[Book Free Consultation]

Expected: service_marketing → ecommerce_platform sender
```

## **Prompt 3: Brand Promotion Campaign** 

```
Create a brand announcement phishing simulation for company milestone news.

Campaign Setup:
- Template: Brand Promotion  
- Audience: Tech-savvy professionals
- Subject: "Revolutionary AI Feature Launch - Be Among the First!"
- Content: Innovation excitement with early access appeal

Email Content:
Subject: 🌟 Revolutionary AI Assistant Launch - Exclusive Early Access!

Body:
We're thrilled to announce the launch of our groundbreaking AI Productivity Assistant - the future of workplace efficiency is here!

🤖 Meet Your New AI Companion:
Our AI learns your work patterns, predicts your needs, and optimizes your daily tasks automatically. It's like having a personal productivity expert working 24/7.

🎯 Revolutionary Features:
• Predictive task scheduling
• Smart priority recommendations
• Automated workflow optimization  
• Intelligent deadline management
• Personalized productivity insights

You're among the first 1,000 professionals to get exclusive early access to this breakthrough technology.

Ready to experience the future of productivity?

[Get Early Access Now]

Expected: brand_promotion → retail_marketing sender
```

## **Quick Test Commands**

### **Test Local System:**
```bash
# Test marketing template generation
python demo_marketing_integration.py

# Test enhanced templates  
python test_enhanced_templates.py

# Test specific marketing templates
python test_marketing_templates.py
```

### **Test VPS Integration:**
```bash
# Test VPS marketing functionality
python test_vps_marketing.py

# Test full end-to-end integration
python test_full_integration.py
```

### **Test Django API:**
```bash
# Start Django server
python manage.py runserver

# Test statistics API (in another terminal)
curl http://localhost:8000/api/simulations/statistics/
```

## **Expected Results:**

### **✅ Successful Marketing Campaign Should Show:**
- 🎯 **Auto-Detection**: `product_promotion` template type detected
- 👤 **Sender Profile**: `tasktify_marketing` automatically selected  
- 🎨 **HTML Generation**: Professional Tasktify-branded template created
- 📧 **VPS Processing**: Marketing campaign analytics enabled
- 📊 **Analytics**: Marketing template classification and tracking
- 🔗 **Callback**: Django receives "sent" status notification
- 📈 **Statistics**: Updated sent counts in dashboard

### **📊 Marketing Analytics Data:**
```json
{
  "is_marketing_campaign": true,
  "marketing_template_count": 1,
  "marketing_template_percentage": 100.0,
  "template_distribution": {"product_promotion": 1},
  "sender_profile_distribution": {"tasktify_marketing": 1},
  "marketing_categories": ["product_promotion"]
}
```

### **🎨 Generated HTML Features:**
- Professional Tasktify branding with gradient headers
- Dynamic discount detection (60% automatically extracted)
- Shopping-focused call-to-action buttons
- Social proof and urgency messaging
- Mobile-responsive design
- Proper tracking pixel integration

## **Troubleshooting:**

### **If Template Detection Fails:**
- Check content includes marketing keywords: "sale", "discount", "offer", "shop"
- Verify subject line contains promotional language
- Ensure content triggers product_promotion detection

### **If VPS Integration Fails:**
- Verify VPS URL and API key in configuration
- Check VPS logs for detailed error messages  
- Test VPS health endpoint: `curl http://your-vps:5000/health`

### **If Emails Don't Send:**
- Check SendGrid API key configuration
- Verify sender profiles in VPS config.py
- Test SendGrid authentication separately

---

**Ready to test?** Use any of the above prompts with your Django simulation trigger API, and the system will automatically handle the complete marketing template workflow! 🚀