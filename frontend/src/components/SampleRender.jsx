import React from "react";
const data = {
  personalInformation: {
    name: "Sachin Bisht",
    email: "sachinbisht2961@gmail.com",
    phone: "8077957219",
    location: null,
  },
  summary:
    "Full Stack Developer with expertise in scalable Java applications, Spring Boot, microservices, and AI integration. Proven ability to develop secure, high-performance full stack systems and work in cross-functional teams. Experience in cloud technologies (GCP, Azure), digital automation, and asset lifecycle prediction.",
  workExperience: [
    {
      company: "Infosys Limited",
      position: "Specialist Programmer",
      duration: "Oct 2023 - Present",
      responsibilities: [
        "Spearheaded the replacement of a legacy Excel processing library with a modern alternative, improving file processing efficiency by 87%, reducing memory usage by 64%, and enhancing performance for client.",
        "In a team of 6, executed a Retrieval-Augmented Generation (RAG) system to extract dynamic templates from clustered document data, reducing manual work by 90%.",
        "Collaborated with UI/UX designers to develop and maintain full stack Java Spring Boot applications with secure RESTful APIs, focusing on performance, scalability, and clean architecture.",
        "Contributed to designing and implementing unit test cases for multiple services, attaining overall 80% test coverage to enhance code reliability and maintainability.",
        "Worked on cloud-native development using Google Cloud Platform (GCP) and familiar with Azure deployments. Utilized Docker and CI/CD practices for seamless integration.",
      ],
      techStack: [
        "Java",
        "Spring Boot",
        "Python",
        "Langchain",
        "Gemini AI",
        "S3",
        "Git",
        "Bitbucket",
        "FastAPI",
        "Unit Testing",
        "CI/CD",
        "GCP",
        "Docker",
      ],
    },
  ],
  education: [
    {
      institution: "Chandigarh University",
      degree: "Bachelor of Engineering",
      year: "2019 - 2023",
    },
  ],
  skills: [
    "Java",
    "Python",
    "JavaScript",
    "HTML",
    "CSS",
    "SQL",
    "Spring Boot",
    "Hibernate",
    "React",
    "TypeScript",
    "JUnit",
    "Langchain",
    "Git",
    "Bitbucket",
    "Docker",
    "Postman",
    "Maven/Gradle",
    "CI/CD (GitHub Actions, Bitbucket Pipelines)",
    "Google Cloud Platform",
    "Azure",
    "AWS",
    "Microservices",
    "REST API Design",
    "Security Best Practices",
  ],
  projects: [
    {
      name: "AI Resume Generator",
      description:
        "Developed an AI-driven resume builder, integrating AI-powered suggestions for enhanced job experience and profile customization. The application allows the user to download and share their resume.",
      technologies: ["Strapi", "ReactJs", "Gemini AI", "Tailwind"],
    },
    {
      name: "News Aggregator",
      description:
        "Built a full-stack news aggregator using News API, JWT authentication, and Gemini AI, ensuring secure access while generating AI-powered news summaries for better readability.",
      technologies: [
        "Java Spring",
        "React-Redux",
        "JWT",
        "News API",
        "Gemini AI",
      ],
    },
    {
      name: "Asset Lifecycle Predictor (POC)",
      description:
        "Designed a microservice to simulate prediction of asset wear-out using historical input and scheduling logic. Integrated Spring Boot with PostgreSQL for persistence and used Docker for isolated testing.",
      technologies: ["Java Spring Boot", "SQL", "Microservices", "Docker"],
    },
  ],
  certificationsAndAwards: [
    "Finalist - Infosys Internal Make-a-thon",
    "First Runner-Up - Walmart Hackathon (100+ teams), Jan 2023",
    "Competitive Programmer - 4* @ CodeChef, Specialist @ Codeforces",
    "Google Cloud Certified - Associate Cloud Engineer, Valid till May 2026",
    "PCAP - Certified Associate Python Programmer, Issued July 2024",
  ],
};
export default function SampleRender() {
  return (
    <div className="min-h-screen bg-white text-gray-800 font-sans">
      {" "}
      <section className="py-20 px-6 bg-gradient-to-r from-blue-500 to-indigo-600 text-white">
        {" "}
        <div className="container mx-auto text-center">
          {" "}
          <h1 className="text-5xl font-bold mb-4">
            {data.personalInformation.name}
          </h1>{" "}
          <p className="text-xl mb-2">{data.personalInformation.email}</p>{" "}
          <p className="text-xl">{data.personalInformation.phone}</p>{" "}
        </div>{" "}
      </section>{" "}
      <section className="py-16 px-6">
        {" "}
        <div className="container mx-auto">
          {" "}
          <h2 className="text-3xl font-bold mb-6">About Me</h2>{" "}
          <p className="text-lg max-w-3xl mx-auto">{data.summary}</p>{" "}
        </div>{" "}
      </section>{" "}
      <section className="py-16 px-6 bg-gray-50">
        {" "}
        <div className="container mx-auto">
          {" "}
          <h2 className="text-3xl font-bold mb-8">Work Experience</h2>{" "}
          {data.workExperience.map((exp, i) => (
            <div key={i} className="mb-12">
              {" "}
              <h3 className="text-2xl font-bold mb-2">
                {exp.position} @ {exp.company}
              </h3>{" "}
              <p className="text-gray-600 mb-4">{exp.duration}</p>{" "}
              <ul className="list-disc list-inside space-y-2">
                {" "}
                {exp.responsibilities.map((resp, j) => (
                  <li key={j}>{resp}</li>
                ))}{" "}
              </ul>{" "}
            </div>
          ))}{" "}
        </div>{" "}
      </section>{" "}
      <section className="py-16 px-6">
        {" "}
        <div className="container mx-auto">
          {" "}
          <h2 className="text-3xl font-bold mb-8">Education</h2>{" "}
          {data.education.map((edu, i) => (
            <div key={i} className="mb-6">
              {" "}
              <h3 className="text-xl font-bold">
                {edu.degree} from {edu.institution}
              </h3>{" "}
              <p className="text-gray-600">{edu.year}</p>{" "}
            </div>
          ))}{" "}
        </div>{" "}
      </section>{" "}
      <section className="py-16 px-6 bg-gray-50">
        {" "}
        <div className="container mx-auto">
          {" "}
          <h2 className="text-3xl font-bold mb-8">Skills</h2>{" "}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {" "}
            <div>
              {" "}
              <h3 className="text-xl font-bold mb-4">Technical</h3>{" "}
              <ul className="list-disc list-inside space-y-2">
                {" "}
                {data.skills.map((skill, i) => (
                  <li key={i}>{skill}</li>
                ))}{" "}
              </ul>{" "}
            </div>{" "}
          </div>{" "}
        </div>{" "}
      </section>{" "}
      <section className="py-16 px-6">
        {" "}
        <div className="container mx-auto">
          {" "}
          <h2 className="text-3xl font-bold mb-8">Projects</h2>{" "}
          {data.projects.map((project, i) => (
            <div key={i} className="mb-10 p-6 bg-white rounded-lg shadow-md">
              {" "}
              <h3 className="text-2xl font-bold mb-2">{project.name}</h3>{" "}
              <p className="mb-4">{project.description}</p>{" "}
              <p className="text-gray-600">
                Technologies: {project.technologies.join(", ")}
              </p>{" "}
            </div>
          ))}{" "}
        </div>{" "}
      </section>{" "}
      <section className="py-20 px-6 bg-gradient-to-r from-green-500 to-teal-600 text-white">
        {" "}
        <div className="container mx-auto text-center">
          {" "}
          <h2 className="text-3xl font-bold mb-6">Contact</h2>{" "}
          <p className="text-xl mb-2">{data.personalInformation.email}</p>{" "}
          <p className="text-xl">{data.personalInformation.phone}</p>{" "}
        </div>{" "}
      </section>{" "}
    </div>
  );
}
