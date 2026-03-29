import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

const QUESTION_BANK = [
  { q: "What is 10 / 2?", opts: ["2", "5", "10"], a: "5" },
  { q: "Which HTML tag is for a link?", opts: ["<link>", "<a>", "<href>"], a: "<a>" },
  { q: "React is a ____ library.", opts: ["Java", "CSS", "JavaScript"], a: "JavaScript" },
  { q: "What does CSS stand for?", opts: ["Colorful Style Sheets", "Cascading Style Sheets", "Computer Style Sheets"], a: "Cascading Style Sheets" },
  { q: "Which symbol is used for comments in Python?", opts: ["//", "/*", "#"], a: "#" },
  { q: "What is the result of 3**2 in Python?", opts: ["6", "9", "27"], a: "9" },
  { q: "Which company developed React?", opts: ["Google", "Meta", "Microsoft"], a: "Meta" }
];

function App() {
  const [quizState, setQuizState] = useState('START');
  const [activeQuestions, setActiveQuestions] = useState([]);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [score, setScore] = useState(0);
  const [startTime, setStartTime] = useState(null);
  const [roadmap, setRoadmap] = useState(null);
  const [loading, setLoading] = useState(false);

  const startQuiz = () => {
    const shuffled = [...QUESTION_BANK].sort(() => 0.5 - Math.random());
    setActiveQuestions(shuffled.slice(0, 4));
    setScore(0);
    setCurrentQuestion(0);
    setStartTime(Date.now());
    setRoadmap(null);
    setQuizState('QUIZ');
  };

  const handleAnswer = (ans) => {
    // We calculate the new score locally to avoid the "async state" bug
    let updatedScore = score;
    if (ans === activeQuestions[currentQuestion].a) {
      updatedScore = score + 1;
      setScore(updatedScore);
    }
    
    if (currentQuestion + 1 < activeQuestions.length) {
      setCurrentQuestion(currentQuestion + 1);
    } else {
      const timeFinished = Math.floor((Date.now() - startTime) / 1000);
      // Pass the updatedScore directly to the results function
      submitResults(timeFinished, updatedScore);
    }
  };

  const submitResults = async (timeTaken, finalCorrectAnswers) => {
    setLoading(true);
    setQuizState('RESULT');
    
    // Calculate percentage based on the fresh score passed in
    const finalPercentage = Math.round((finalCorrectAnswers / activeQuestions.length) * 100);
    
    try {
      const res = await axios.post('http://127.0.0.1:8000/predict', {
        score: finalPercentage,
        time_taken: timeTaken
      });
      setRoadmap(res.data);
    } catch (e) {
      alert("FastAPI Error: Is Terminal 1 running?");
    }
    setLoading(false);
  };

  return (
    <div className="container">
      <div className="card">
        {quizState === 'START' && (
          <div className="start-screen">
            <h1>Intelligent Path Creator</h1>
            <p>Test your skills. Get an AI-powered roadmap.</p>
            <button className="main-btn" onClick={startQuiz}>Start Assessment</button>
          </div>
        )}

        {quizState === 'QUIZ' && (
          <div className="quiz-screen">
            <div className="quiz-header">
              <span>Question {currentQuestion + 1} of {activeQuestions.length}</span>
            </div>
            <h2 className="question-text">{activeQuestions[currentQuestion].q}</h2>
            <div className="options-grid">
              {activeQuestions[currentQuestion].opts.map(o => (
                <button key={o} className="opt-btn" onClick={() => handleAnswer(o)}>{o}</button>
              ))}
            </div>
          </div>
        )}

        {quizState === 'RESULT' && (
          <div className="result-screen">
            {loading ? (
              <div className="loader">AI is analyzing your performance...</div>
            ) : roadmap ? (
              <div className="roadmap-container">
                <div className="badge">{roadmap.title}</div>
                <p className="description">{roadmap.desc}</p>
                <div className="timeline">
                  {roadmap.steps.map((step, index) => (
                    <div key={index} className="step-card">
                      <div className="step-num">{index + 1}</div>
                      <div className="step-content">{step}</div>
                    </div>
                  ))}
                </div>
                <button className="retry-btn" onClick={() => setQuizState('START')}>New Assessment</button>
              </div>
            ) : <div className="loader">Waiting for AI...</div>}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;