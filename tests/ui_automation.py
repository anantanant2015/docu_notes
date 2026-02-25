"""
Selenium UI Automation Tests for PyLearn
Tests the complete user workflow from login through learning activities
"""

import time
from django.contrib.auth import get_user_model
from django.test import LiveServerTestCase
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from core.models import Category, Topic, Note, Question, Choice, UserProgress

User = get_user_model()


class UIAutomationTestBase(LiveServerTestCase):
    """Base class for UI automation tests with common setup and utilities"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Initialize headless Chrome driver
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--start-maximized')
        
        try:
            cls.driver = webdriver.Chrome(options=options)
        except Exception:
            # Fallback to Firefox if Chrome not available
            cls.driver = webdriver.Firefox()
        cls.driver.implicitly_wait(10)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        """Create test data"""
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

        # Create test categories and topics
        self.python_category = Category.add_root(
            name='Python Basics',
            description='Learn Python from scratch'
        )

        self.topic1 = Topic.objects.create(
            category=self.python_category,
            title='Hello World',
            description='Your first Python program',
            content='<p>Learn how to print text in Python</p>',
            difficulty_level='beginner',
            order=1
        )

        self.topic2 = Topic.objects.create(
            category=self.python_category,
            title='Variables and Types',
            description='Understanding Python data types',
            content='<p>Variables store data values</p>',
            difficulty_level='beginner',
            order=2
        )

        # Create notes for topic
        self.note = Note.objects.create(
            topic=self.topic1,
            title='print() function',
            content='print("Hello, World!")',
            note_type='code',
            order=1
        )

        # Create quiz questions
        self.question1 = Question.objects.create(
            topic=self.topic1,
            question_text='What does print() do?',
            question_type='single',
            order=1
        )

        self.choice1_correct = Choice.objects.create(
            question=self.question1,
            choice_text='Displays output to console',
            is_correct=True,
            order=1
        )

        self.choice1_wrong = Choice.objects.create(
            question=self.question1,
            choice_text='Calculates mathematical values',
            is_correct=False,
            order=2
        )

        self.question2 = Question.objects.create(
            topic=self.topic2,
            question_text='Which is a valid variable name?',
            question_type='single',
            order=1
        )

        self.choice2_correct = Choice.objects.create(
            question=self.question2,
            choice_text='my_variable = 5',
            is_correct=True,
            order=1
        )

        self.choice2_wrong = Choice.objects.create(
            question=self.question2,
            choice_text='5variable = my',
            is_correct=False,
            order=2
        )

    def login(self, username='testuser', password='testpass123'):
        """Helper method to login user"""
        self.driver.get(f'{self.live_server_url}/admin/login/')
        
        username_field = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.NAME, 'username'))
        )
        password_field = self.driver.find_element(By.NAME, 'password')
        
        username_field.send_keys(username)
        password_field.send_keys(password)
        password_field.send_keys(Keys.RETURN)
        
        # Wait for redirect to homepage
        WebDriverWait(self.driver, 10).until(
            lambda driver: '/admin/' not in driver.current_url
        )

    def wait_for_element(self, by, value, timeout=10):
        """Helper to wait for element presence"""
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )

    def wait_for_clickable(self, by, value, timeout=10):
        """Helper to wait for element to be clickable"""
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )


class LoginAndNavigationTests(UIAutomationTestBase):
    """Test user login and navigation through categories"""

    def test_00_user_can_login(self):
        """Test: User can successfully login"""
        self.driver.get(f'{self.live_server_url}/')
        self.login()
        
        # Verify user is on homepage
        self.assertIn(self.live_server_url + '/', self.driver.current_url)

    def test_01_user_can_navigate_to_topic(self):
        """Test: User can navigate from category to topic"""
        self.driver.get(f'{self.live_server_url}/')
        self.login()
        
        # Wait for category to load
        category_link = self.wait_for_element(
            By.PARTIAL_LINK_TEXT, 'Python Basics'
        )
        self.assertIsNotNone(category_link)
        
        # Navigate to first topic
        topic_link = self.wait_for_element(
            By.PARTIAL_LINK_TEXT, 'Hello World'
        )
        topic_link.click()
        
        # Verify topic content is displayed
        topic_title = self.wait_for_element(By.TAG_NAME, 'h2')
        self.assertIn('Hello World', topic_title.text)

    def test_02_topic_content_loads(self):
        """Test: Topic content and notes are displayed correctly"""
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        
        # Verify topic title
        topic_title = self.wait_for_element(By.TAG_NAME, 'h2')
        self.assertEqual(topic_title.text, 'Hello World')
        
        # Verify content is present
        content_div = self.wait_for_element(By.CLASS_NAME, 'topic-content')
        self.assertIn('print', content_div.text)


class QuizTests(UIAutomationTestBase):
    """Test quiz functionality and progress tracking"""

    def test_03_user_can_start_quiz(self):
        """Test: User can start quiz from topic view"""
        self.driver.get(f'{self.live_server_url}/')
        self.login()
        
        # Navigate to topic with quiz
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        
        # Click Take Quiz button
        quiz_btn = self.wait_for_clickable(By.PARTIAL_LINK_TEXT, 'Take Quiz')
        quiz_btn.click()
        
        # Verify quiz content appears
        quiz_div = self.wait_for_element(By.CLASS_NAME, 'quiz')
        self.assertIsNotNone(quiz_div)

    def test_04_user_can_submit_correct_answer(self):
        """Test: User can submit quiz and score updates"""
        self.driver.get(f'{self.live_server_url}/')
        self.login()
        
        # Navigate to quiz
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        quiz_btn = self.wait_for_clickable(By.PARTIAL_LINK_TEXT, 'Take Quiz')
        quiz_btn.click()
        
        # Select correct answer
        radio_btn = self.wait_for_clickable(
            By.CSS_SELECTOR,
            f'input[value="{self.choice1_correct.id}"]'
        )
        radio_btn.click()
        
        # Submit quiz
        submit_btn = self.wait_for_clickable(By.XPATH, "//button[contains(text(), 'Submit')]")
        submit_btn.click()
        
        # Wait for result to display
        result_div = self.wait_for_element(By.CLASS_NAME, 'quiz-result')
        self.assertIsNotNone(result_div)
        
        # Verify high score appears
        time.sleep(1)
        result_text = result_div.text
        self.assertIn('100', result_text)

    def test_05_user_progress_is_tracked(self):
        """Test: UserProgress is updated after quiz submission"""
        self.driver.get(f'{self.live_server_url}/')
        self.login()
        
        # Take quiz
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        quiz_btn = self.wait_for_clickable(By.PARTIAL_LINK_TEXT, 'Take Quiz')
        quiz_btn.click()
        
        # Select and submit
        radio_btn = self.wait_for_clickable(
            By.CSS_SELECTOR,
            f'input[value="{self.choice1_correct.id}"]'
        )
        radio_btn.click()
        
        submit_btn = self.wait_for_clickable(By.XPATH, "//button[contains(text(), 'Submit')]")
        submit_btn.click()
        
        # Verify UserProgress was created
        progress = UserProgress.objects.get(user=self.user, topic=self.topic1)
        self.assertEqual(progress.quiz_score, 100.0)
        self.assertTrue(progress.is_completed)


class CodeEditorTests(UIAutomationTestBase):
    """Test code editor and code execution"""

    def test_06_code_editor_visible(self):
        """Test: Code editor is visible on topic page"""
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        
        # Look for editor
        editor = self.wait_for_element(By.ID, 'code-editor')
        self.assertIsNotNone(editor)

    def test_07_user_can_execute_code(self):
        """Test: User can execute Python code and see output"""
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        
        # Clear default code and write new code
        editor_textarea = self.wait_for_element(By.ID, 'code-editor')
        self.driver.execute_script(
            "arguments[0].value = 'print(\"Hello from PyLearn\")'",
            editor_textarea
        )
        
        # Click execute button
        execute_btn = self.wait_for_clickable(By.ID, 'execute-btn')
        execute_btn.click()
        
        # Wait for output to appear
        time.sleep(2)
        output_div = self.wait_for_element(By.ID, 'console-output')
        
        # Verify output contains expected text
        output_text = output_div.text
        self.assertIn('Hello from PyLearn', output_text)

    def test_08_code_error_handling(self):
        """Test: Code errors are displayed in console"""
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        
        # Write code with error
        editor_textarea = self.wait_for_element(By.ID, 'code-editor')
        self.driver.execute_script(
            "arguments[0].value = '1 / 0  # Division by zero'",
            editor_textarea
        )
        
        # Execute
        execute_btn = self.wait_for_clickable(By.ID, 'execute-btn')
        execute_btn.click()
        
        # Wait for error output
        time.sleep(2)
        output_div = self.wait_for_element(By.ID, 'console-output')
        
        # Verify error is displayed
        output_text = output_div.text
        self.assertIn('ZeroDivisionError', output_text)


class CompleteWorkflowTest(UIAutomationTestBase):
    """Integration test for complete learning workflow"""

    def test_09_complete_learning_workflow(self):
        """Test: Complete workflow from login to quiz to code execution"""
        # Step 1: Login
        self.driver.get(f'{self.live_server_url}/')
        self.login()
        
        # Step 2: Navigate to topic
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        topic_title = self.wait_for_element(By.TAG_NAME, 'h2')
        self.assertEqual(topic_title.text, 'Hello World')
        
        # Step 3: Take quiz
        quiz_btn = self.wait_for_clickable(By.PARTIAL_LINK_TEXT, 'Take Quiz')
        quiz_btn.click()
        
        # Submit correct answer
        radio_btn = self.wait_for_clickable(
            By.CSS_SELECTOR,
            f'input[value="{self.choice1_correct.id}"]'
        )
        radio_btn.click()
        
        submit_btn = self.wait_for_clickable(By.XPATH, "//button[contains(text(), 'Submit')]")
        submit_btn.click()
        
        # Step 4: Execute code
        time.sleep(1)
        editor_textarea = self.wait_for_element(By.ID, 'code-editor')
        self.driver.execute_script(
            "arguments[0].value = 'print(\"Learning Complete!\")'",
            editor_textarea
        )
        
        execute_btn = self.wait_for_clickable(By.ID, 'execute-btn')
        execute_btn.click()
        
        time.sleep(2)
        output_div = self.wait_for_element(By.ID, 'console-output')
        self.assertIn('Learning Complete', output_div.text)
        
        # Verify progress was tracked
        progress = UserProgress.objects.get(user=self.user, topic=self.topic1)
        self.assertEqual(progress.quiz_score, 100.0)


class PerformanceTests(UIAutomationTestBase):
    """Test application performance and responsiveness"""

    def test_10_page_load_performance(self):
        """Test: Pages load within reasonable time"""
        start = time.time()
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')
        elapsed = time.time() - start

        # Page should load within 5 seconds
        self.assertLess(elapsed, 5.0)

    def test_11_code_execution_timeout(self):
        """Test: Code execution respects timeout"""
        self.driver.get(f'{self.live_server_url}/topic/{self.topic1.id}/')

        # Write code that would timeout
        editor_textarea = self.wait_for_element(By.ID, 'code-editor')
        self.driver.execute_script(
            "arguments[0].value = 'import time\\ntime.sleep(5)'",
            editor_textarea
        )

        # Execute
        execute_btn = self.wait_for_clickable(By.ID, 'execute-btn')
        execute_btn.click()

        time.sleep(4)  # Wait for timeout

        # Should timeout around 3 seconds
        output_div = self.wait_for_element(By.ID, 'console-output')
        output_text = output_div.text
        self.assertIn('timeout', output_text.lower())
