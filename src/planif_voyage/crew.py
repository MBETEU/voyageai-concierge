from crewai import Agent, Crew, LLM, Process, Task
from crewai.project import CrewBase, agent, crew, task

from planif_voyage.tools.travel_tools import CountryInfoTool, WeatherForecastTool


@CrewBase
class PlanifVoyage:
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def _llm(self) -> LLM:
        return LLM(
            model="groq/openai/gpt-oss-120b",
            max_tokens=4096,
        )

    @agent
    def destination_expert(self) -> Agent:
        return Agent(
            config=self.agents_config["destination_expert"],
            tools=[CountryInfoTool(), WeatherForecastTool()],
            llm=self._llm(),
            max_iter=2,
            verbose=True,
        )

    @agent
    def itinerary_planner(self) -> Agent:
        return Agent(
            config=self.agents_config["itinerary_planner"],
            llm=self._llm(),
            max_iter=2,
            verbose=True,
        )

    @agent
    def budget_manager(self) -> Agent:
        return Agent(
            config=self.agents_config["budget_manager"],
            llm=self._llm(),
            max_iter=2,
            verbose=True,
        )

    @task
    def destination_research_task(self) -> Task:
        return Task(config=self.tasks_config["destination_research_task"])

    @task
    def itinerary_planning_task(self) -> Task:
        return Task(
            config=self.tasks_config["itinerary_planning_task"],
            context=[self.destination_research_task()],
        )

    @task
    def budget_and_carnet_task(self) -> Task:
        return Task(
            config=self.tasks_config["budget_and_carnet_task"],
            context=[self.itinerary_planning_task()],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            max_rpm=4,
            verbose=True,
        )