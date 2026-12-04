import {
  Controller,
  Get,
  Post,
  Body,
  Patch,
  Param,
  Delete,
} from '@nestjs/common';

import { FinalGeneratedSpecialScheduledService } from './final_generated_special_scheduled.service';
import { CreateFinalGeneratedSpecialScheduledDto } from './dto/create-final_generated_special_scheduled.dto';
import { UpdateFinalGeneratedSpecialScheduledDto } from './dto/update-final_generated_special_scheduled.dto';

@Controller('final-generated-special-scheduled')
export class FinalGeneratedSpecialScheduledController {
  constructor(
    private readonly finalGeneratedSpecialScheduledService: FinalGeneratedSpecialScheduledService,
  ) {}

  // Save one special schedule
  @Post()
  create(
    @Body()
    createDto: CreateFinalGeneratedSpecialScheduledDto,
  ) {
    return this.finalGeneratedSpecialScheduledService.create(createDto);
  }

  // Save multiple special schedules with optional override
  @Post('bulk')
  createMany(
    @Body()
    body:
      | {
          schedules?: CreateFinalGeneratedSpecialScheduledDto[];
          override?: boolean;
        }
      | CreateFinalGeneratedSpecialScheduledDto[],
  ) {
    const schedules = Array.isArray(body) ? body : body.schedules;

    const override = Array.isArray(body) ? false : (body.override ?? false);

    return this.finalGeneratedSpecialScheduledService.createMany(
      schedules ?? [],
      override,
    );
  }

  // Save manually created special schedules
  @Post('manual-bulk')
  createManualMany(
    @Body()
    createDtos: CreateFinalGeneratedSpecialScheduledDto[],
  ) {
    return this.finalGeneratedSpecialScheduledService.createManualMany(
      createDtos,
    );
  }

  // Get all special schedules
  @Get('get-all-final-special-schedules')
  findAll() {
    return this.finalGeneratedSpecialScheduledService.findAll();
  }

  // Get one special schedule
  @Get(':id')
  findOne(@Param('id') id: string) {
    return this.finalGeneratedSpecialScheduledService.findOne(+id);
  }

  // Update special schedule
  @Patch(':id')
  update(
    @Param('id') id: string,
    @Body()
    updateDto: UpdateFinalGeneratedSpecialScheduledDto,
  ) {
    return this.finalGeneratedSpecialScheduledService.update(+id, updateDto);
  }

  // Delete special schedule
  @Delete(':id')
  remove(@Param('id') id: string) {
    return this.finalGeneratedSpecialScheduledService.remove(+id);
  }
}
