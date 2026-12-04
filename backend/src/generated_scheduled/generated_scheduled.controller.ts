  import {
    Controller,
    Get,
    Post,
    Body,
    Patch,
    Param,
    Delete,
    Query,
  } from '@nestjs/common';

  import { GeneratedScheduledService } from './generated_scheduled.service';
  import { CreateGeneratedScheduledDto } from './dto/create-generated_scheduled.dto';
  import { UpdateGeneratedScheduledDto } from './dto/update-generated_scheduled.dto';

  @Controller('generated-scheduled')
  export class GeneratedScheduledController {
    constructor(
      private readonly generatedScheduledService: GeneratedScheduledService,
    ) {}

    @Post()
    create(@Body() createGeneratedScheduledDto: CreateGeneratedScheduledDto) {
      return this.generatedScheduledService.create(createGeneratedScheduledDto);
    }
    /**
     * ⭐ Run Special Scheduler (IADS)
     */
    @Get('special-load')
    async runSpecialScheduler() {
      const data =
        await this.generatedScheduledService.runPythonSchedulerSpecial();

      return {
        success: true,
        message: 'Special Scheduler executed successfully.',
        data,
      };
    }
    /**
     * ⭐ Run Python Scheduler
     */
    @Get('load')
    async runScheduler() {
      const data = await this.generatedScheduledService.runPythonScheduler();

      return {
        success: true,
        data,
      };
    }

    /**
     * ⭐ Run Pre-Assessment (feasibility check — no GA run)
     */
    @Get('pre-assessment')
    async runPreAssessment(
      @Query('institute_id') instituteId?: string,
      @Query('program_id') programId?: string,
    ) {
      const data = await this.generatedScheduledService.runPythonFeasibility(
        instituteId,
        programId,
      );

      return {
        success: true,
        data,
      };
    }

    /**
     * ⭐ Read JSON output
     */
    @Get('generate')
    getGeneratedSchedule() {
      const data = this.generatedScheduledService.getFacultyLoadingFromFile();

      return {
        success: true,
        data,
      };
    }

    @Get()
    findAll() {
      return this.generatedScheduledService.findAll();
    }

    @Get(':id')
    findOne(@Param('id') id: string) {
      return this.generatedScheduledService.findOne(+id);
    }

    @Patch(':id')
    update(
      @Param('id') id: string,
      @Body() updateGeneratedScheduledDto: UpdateGeneratedScheduledDto,
    ) {
      return this.generatedScheduledService.update(
        +id,
        updateGeneratedScheduledDto,
      );
    }

    @Delete(':id')
    remove(@Param('id') id: string) {
      return this.generatedScheduledService.remove(+id);
    }
  }
