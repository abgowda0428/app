import React, { useState } from "react";
import axios from "axios";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { toast } from "sonner";
import { Database, Play, Loader2, Check, X } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Text2SQL = () => {
  const [dbUri, setDbUri] = useState("sqlite:////app/backend/sample_company.db");
  const [dbType, setDbType] = useState("sqlite");
  const [isConnected, setIsConnected] = useState(false);
  const [schema, setSchema] = useState(null);
  const [question, setQuestion] = useState("");
  const [sqlQuery, setSqlQuery] = useState("");
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [queryLoading, setQueryLoading] = useState(false);

  const handleConnect = async () => {
    if (!dbUri.trim()) {
      toast.error("Please enter a database URI");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/connect`, {
        db_uri: dbUri,
        db_type: dbType
      });

      if (response.data.success) {
        setIsConnected(true);
        setSchema(response.data.schema);
        toast.success("Connected to database successfully!");
      } else {
        toast.error(response.data.message);
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || "Connection failed");
    } finally {
      setLoading(false);
    }
  };

  const handleDisconnect = async () => {
    try {
      await axios.post(`${API}/disconnect`);
      setIsConnected(false);
      setSchema(null);
      setSqlQuery("");
      setResults(null);
      toast.success("Disconnected successfully");
    } catch (error) {
      toast.error("Disconnect failed");
    }
  };

  const handleQuery = async () => {
    if (!question.trim()) {
      toast.error("Please enter a question");
      return;
    }

    if (!isConnected) {
      toast.error("Please connect to a database first");
      return;
    }

    setQueryLoading(true);
    setSqlQuery("");
    setResults(null);

    try {
      const response = await axios.post(`${API}/query`, {
        question: question
      });

      if (response.data.success) {
        setSqlQuery(response.data.sql_query);
        setResults(response.data.data);
        toast.success("Query executed successfully!");
      } else {
        toast.error(response.data.message);
        setSqlQuery(response.data.sql_query || "");
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || "Query failed");
    } finally {
      setQueryLoading(false);
    }
  };

  const sampleQuestions = [
    "Show all employees in the Engineering department",
    "What is the average salary by department?",
    "List all projects with budget greater than $100,000",
    "Who are the top 3 highest paid employees?"
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-cyan-50 p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-5xl md:text-6xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-cyan-600 bg-clip-text text-transparent" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>
            Text2SQL
          </h1>
          <p className="text-lg text-gray-600" style={{ fontFamily: 'Inter, sans-serif' }}>
            Convert natural language to SQL queries instantly
          </p>
        </div>

        {/* Database Connection Card */}
        <Card className="mb-6 shadow-lg" data-testid="connection-card">
          <CardHeader>
            <CardTitle className="flex items-center gap-2" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>
              <Database className="w-6 h-6" />
              Database Connection
            </CardTitle>
            <CardDescription>Connect to any database (SQLite, MySQL, PostgreSQL)</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex gap-4">
              <div className="flex-1">
                <label className="block text-sm font-medium mb-2">Database Type</label>
                <Select value={dbType} onValueChange={setDbType} disabled={isConnected}>
                  <SelectTrigger data-testid="db-type-select">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="sqlite">SQLite</SelectItem>
                    <SelectItem value="mysql">MySQL</SelectItem>
                    <SelectItem value="postgresql">PostgreSQL</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">Connection URI</label>
              <Input
                data-testid="db-uri-input"
                type="text"
                value={dbUri}
                onChange={(e) => setDbUri(e.target.value)}
                placeholder="sqlite:///path/to/database.db"
                disabled={isConnected}
                className="font-mono text-sm"
              />
              <p className="text-xs text-gray-500 mt-1">
                Example: sqlite:////app/backend/sample_company.db
              </p>
            </div>

            <div className="flex gap-3">
              {!isConnected ? (
                <Button
                  data-testid="connect-button"
                  onClick={handleConnect}
                  disabled={loading}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  {loading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Connecting...
                    </>
                  ) : (
                    <>
                      <Database className="mr-2 h-4 w-4" />
                      Connect
                    </>
                  )}
                </Button>
              ) : (
                <Button
                  data-testid="disconnect-button"
                  onClick={handleDisconnect}
                  variant="destructive"
                >
                  <X className="mr-2 h-4 w-4" />
                  Disconnect
                </Button>
              )}
              {isConnected && (
                <div className="flex items-center gap-2 text-green-600 font-medium">
                  <Check className="h-5 w-5" />
                  Connected
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Schema Display */}
        {schema && (
          <Card className="mb-6 shadow-lg" data-testid="schema-card">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Database Schema</CardTitle>
              <CardDescription>Available tables and columns</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Object.entries(schema).map(([tableName, columns]) => (
                  <div key={tableName} className="border rounded-lg p-4 bg-gray-50">
                    <h3 className="font-bold text-blue-600 mb-2" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>
                      {tableName}
                    </h3>
                    <ul className="space-y-1 text-sm">
                      {columns.map((col, idx) => (
                        <li key={idx} className="text-gray-700">
                          <span className="font-medium">{col.name}</span>
                          <span className="text-gray-500"> ({col.type})</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Query Input Card */}
        {isConnected && (
          <Card className="mb-6 shadow-lg" data-testid="query-card">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Ask a Question</CardTitle>
              <CardDescription>Enter your question in natural language</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Your Question</label>
                <Input
                  data-testid="question-input"
                  type="text"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="e.g., Show all employees with salary greater than 100000"
                  onKeyPress={(e) => e.key === 'Enter' && handleQuery()}
                />
              </div>

              <div>
                <p className="text-sm text-gray-600 mb-2">Try these examples:</p>
                <div className="flex flex-wrap gap-2">
                  {sampleQuestions.map((q, idx) => (
                    <button
                      key={idx}
                      data-testid={`sample-question-${idx}`}
                      onClick={() => setQuestion(q)}
                      className="text-xs px-3 py-1.5 bg-blue-100 hover:bg-blue-200 text-blue-700 rounded-full transition-colors"
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>

              <Button
                data-testid="execute-query-button"
                onClick={handleQuery}
                disabled={queryLoading || !question.trim()}
                className="w-full bg-cyan-600 hover:bg-cyan-700"
              >
                {queryLoading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Generating & Executing...
                  </>
                ) : (
                  <>
                    <Play className="mr-2 h-4 w-4" />
                    Execute Query
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        )}

        {/* Generated SQL */}
        {sqlQuery && (
          <Card className="mb-6 shadow-lg" data-testid="sql-output-card">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Generated SQL</CardTitle>
            </CardHeader>
            <CardContent>
              <pre className="bg-gray-900 text-green-400 p-4 rounded-lg overflow-x-auto font-mono text-sm" data-testid="sql-query-display">
                {sqlQuery}
              </pre>
            </CardContent>
          </Card>
        )}

        {/* Results Table */}
        {results && results.length > 0 && (
          <Card className="shadow-lg" data-testid="results-card">
            <CardHeader>
              <CardTitle style={{ fontFamily: 'Space Grotesk, sans-serif' }}>Query Results</CardTitle>
              <CardDescription>{results.length} row(s) returned</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full border-collapse">
                  <thead>
                    <tr className="bg-blue-50">
                      {Object.keys(results[0]).map((key) => (
                        <th key={key} className="border border-gray-300 px-4 py-2 text-left font-semibold">
                          {key}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {results.map((row, idx) => (
                      <tr key={idx} className="hover:bg-gray-50" data-testid={`result-row-${idx}`}>
                        {Object.values(row).map((value, vidx) => (
                          <td key={vidx} className="border border-gray-300 px-4 py-2">
                            {value !== null ? String(value) : "NULL"}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        )}

        {results && results.length === 0 && (
          <Card className="shadow-lg" data-testid="no-results-card">
            <CardContent className="text-center py-8 text-gray-500">
              Query executed successfully but returned no results.
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
};

export default Text2SQL;